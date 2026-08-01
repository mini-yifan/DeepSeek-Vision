#!/usr/bin/env python3
"""DeepSeek Vision: image -> vision model -> 8-field structured description

Gives a text-only main model (e.g., DeepSeek) the ability to see images. Calls an
OpenAI-compatible multimodal endpoint to convert an image into a structured text
note the main model can reason over.

Usage:
    python3 describe.py <image_path> [--question "question"] [--coords]

Environment variables:
    VISION_API_KEY          Optional. Used first; falls back to DASHSCOPE_API_KEY
    DASHSCOPE_API_KEY       Legacy config for compatibility; also usable as Bailian key
    VISION_API_URL          Optional. Full chat/completions URL; defaults to Bailian
    VISION_MODEL            Optional. Vision model ID; defaults to qwen3.7-flash
    VISION_THINKING         Optional. on/off; defaults to on
    VISION_THINKING_PARAM   Optional. Thinking parameter name; defaults to enable_thinking
    VISION_THINKING_ON_VALUE   Optional. JSON value when thinking is on; defaults to true
    VISION_THINKING_OFF_VALUE  Optional. JSON value when thinking is off; defaults to false

Exit codes:
    0  Success; prints a <vision-context> block to stdout
    1  Failure; prints VISION_UNAVAILABLE: <reason> to stderr (the main model must
       clearly inform the user based on this)
"""

import argparse
import base64
import hashlib
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

VISION_CONTEXT_START = "<vision-context>"
VISION_CONTEXT_END = "</vision-context>"
VISUAL_PRIMITIVES_START = "<visual-primitives"
VISUAL_PRIMITIVES_END = "</visual-primitives>"

CACHE_PATH = os.path.expanduser("~/.cache/deepseek-vision-cache.json")
MAX_IMAGE_BYTES = 8 * 1024 * 1024  # 8MB
TIMEOUT_SECONDS = 120
MAX_NOTE_CHARS = 3200
DEFAULT_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
DEFAULT_MODEL = "qwen3.7-flash"
DEFAULT_THINKING_PARAM = "enable_thinking"

EXT_MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}

SYSTEM_PROMPT = (
    "You are the auxiliary vision model. Analyze the image and follow the "
    "requested output format exactly. Do not mention that you are a tool or "
    "that another model will read your answer."
)

BASE_INSTRUCTION = """Analyze this image for another text-only model.
Write the note in the same language as the user's request (Chinese unless asked otherwise).
Return a concise note with these exact sections (keep the English section labels):
image_overview: fixed basic description of what the image is.
visible_text: important OCR or readable text.
objects_and_layout: important objects, positions, counts, and relationships.
charts_or_data: chart/table/data details if present; otherwise say none.
user_request: restate the user's request in one short sentence.
user_request_answer: answer the user's request using the image when possible.
evidence: the visual evidence supporting that answer.
uncertainty: anything unclear, hidden, or guessed.
Do not mention that you are a tool or a separate model."""

COORDS_INSTRUCTION = """
Additionally return a JSON array named visual_primitives with entries:
{"id": "v1", "type": "box", "ref": "short label", "box": [x1, y1, x2, y2], "confidence": 0.0}
Box coordinates are [x1, y1, x2, y2] normalized to 0-1000 (xyxy order).
Include only coordinates that matter for the user request or key spatial evidence.
Output the JSON array as the last section, prefixed with visual_primitives:"""


def _ssl_context():
    """Fall back to certifi when macOS system Python lacks root certificates (use if available, otherwise default)."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def fail(message):
    """Fail gracefully: print VISION_UNAVAILABLE to stderr so the main model can clearly inform the user."""
    print(f"VISION_UNAVAILABLE: {message}", file=sys.stderr)
    sys.exit(1)


def load_image(image_path):
    if not os.path.isfile(image_path):
        fail(f"image file not found: {image_path}")
    size = os.path.getsize(image_path)
    if size <= 0:
        fail(f"image file is empty: {image_path}")
    if size > MAX_IMAGE_BYTES:
        fail(f"image too large ({size} bytes), limit is {MAX_IMAGE_BYTES} bytes")
    ext = os.path.splitext(image_path)[1].lower()
    mime = EXT_MIME.get(ext)
    if not mime:
        fail(f"unsupported image format '{ext}', use PNG/JPG/WEBP")
    with open(image_path, "rb") as f:
        data = f.read()
    return mime, data


def image_hash(data):
    return hashlib.sha256(data).hexdigest()


def _env(name, default=""):
    value = os.environ.get(name)
    return default if value is None else value.strip()


def _json_or_string_env(name, default):
    """Read a JSON-typed environment variable; treat non-JSON text as a plain string."""
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip()


def get_runtime_config(require_api_key=False):
    """Read and validate the endpoint, model, and thinking-mode configuration."""
    api_key = _env("VISION_API_KEY") or _env("DASHSCOPE_API_KEY")
    if require_api_key and not api_key:
        fail(
            "VISION_API_KEY or DASHSCOPE_API_KEY is not set. Configure an API key "
            "for the selected OpenAI-compatible vision endpoint."
        )

    thinking = (_env("VISION_THINKING", "on") or "on").lower()
    if thinking not in {"on", "off"}:
        fail("VISION_THINKING must be 'on' or 'off'")

    thinking_param = _env("VISION_THINKING_PARAM", DEFAULT_THINKING_PARAM) or DEFAULT_THINKING_PARAM
    if not thinking_param:
        fail("VISION_THINKING_PARAM must not be empty")

    return {
        "api_key": api_key,
        "api_url": _env("VISION_API_URL", DEFAULT_API_URL) or DEFAULT_API_URL,
        "model": _env("VISION_MODEL", DEFAULT_MODEL) or DEFAULT_MODEL,
        "thinking": thinking,
        "thinking_param": thinking_param,
        "thinking_value": (
            _json_or_string_env("VISION_THINKING_ON_VALUE", True)
            if thinking == "on"
            else _json_or_string_env("VISION_THINKING_OFF_VALUE", False)
        ),
    }


def read_cache():
    try:
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            parsed = json.load(f)
        if isinstance(parsed, dict) and isinstance(parsed.get("entries"), dict):
            return parsed
    except (OSError, json.JSONDecodeError):
        pass
    return {"version": 1, "entries": {}}


def write_cache(cache):
    try:
        os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
        tmp = f"{CACHE_PATH}.tmp-{os.getpid()}"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False)
        os.replace(tmp, CACHE_PATH)
    except OSError:
        pass  # cache write failures must not affect the main flow


def cache_key(img_hash, question, coords, config=None):
    config = config or get_runtime_config()
    return json.dumps(
        {
            "h": img_hash,
            "q": question or "",
            "c": coords,
            "api_url": config["api_url"],
            "model": config["model"],
            "thinking": config["thinking"],
            "thinking_param": config["thinking_param"],
            "thinking_value": config["thinking_value"],
        },
        sort_keys=True,
    )


def call_vision_model(mime, data, question, coords, config=None):
    config = config or get_runtime_config()
    if not config.get("api_key"):
        fail(
            "VISION_API_KEY or DASHSCOPE_API_KEY is not set. Configure an API key "
            "for the selected OpenAI-compatible vision endpoint."
        )

    instruction = BASE_INSTRUCTION
    if question:
        instruction += f"\n\nUser request:\n{question}"
    if coords:
        instruction += "\n" + COORDS_INSTRUCTION

    payload = {
        "model": config["model"],
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": instruction},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"
                        },
                    },
                ],
            },
        ],
        "temperature": 0.1,
        "stream": False,
    }
    payload[config["thinking_param"]] = config["thinking_value"]

    req = urllib.request.Request(
        config["api_url"],
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {config['api_key']}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS, context=_ssl_context()) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = e.read().decode("utf-8")[:300]
        except OSError:
            pass
        fail(f"vision API HTTP {e.code}: {detail}")
    except urllib.error.URLError as e:
        fail(f"vision API network error: {e.reason}")
    except TimeoutError:
        fail(f"vision API timeout after {TIMEOUT_SECONDS}s")
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        fail(f"vision API returned invalid JSON: {e}")

    note = extract_message_content(body)
    if note is None:
        fail(f"unexpected vision API response: {str(body)[:300]}")
    if not note:
        fail("vision API returned empty content")
    return note


def extract_message_content(body):
    """Extract the final text, ignoring raw reasoning content such as reasoning_content."""
    try:
        content = body["choices"][0]["message"].get("content")
    except (AttributeError, KeyError, IndexError, TypeError):
        return None

    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and isinstance(item.get("text"), str):
                parts.append(item["text"])
        return "".join(parts).strip()
    return None


def format_output(note, coords):
    """Emit the <vision-context> block (may include visual-primitives coordinates)."""
    if coords:
        # try to extract the visual_primitives JSON array from the end of the note
        marker = "visual_primitives:"
        idx = note.rfind(marker)
        primitives = []
        if idx != -1:
            raw = note[idx + len(marker):].strip()
            try:
                primitives = json.loads(raw)
            except json.JSONDecodeError:
                primitives = []
            note = note[:idx].strip()
        prim_lines = []
        for p in primitives[:16]:
            if not isinstance(p, dict):
                continue
            box = p.get("box")
            if not isinstance(box, list) or len(box) != 4:
                continue
            ref = str(p.get("ref") or p.get("id") or "item")[:96]
            conf = p.get("confidence")
            conf_s = "" if conf is None else f" | confidence: {float(conf):.2f}"
            prim_lines.append(
                f"- {p.get('id', 'v')} | type: box | box: [{', '.join(str(int(c)) for c in box)}] | ref: {ref}{conf_s}"
            )
        if prim_lines:
            block = (
                f"{VISUAL_PRIMITIVES_START} coord=\"norm-1000\" box_order=\"xyxy\">\n"
                + "\n".join(prim_lines)
                + f"\n{VISUAL_PRIMITIVES_END}"
            )
            return f"{VISION_CONTEXT_START}\n{note[:MAX_NOTE_CHARS]}\n\n{block}\n{VISION_CONTEXT_END}"
    return f"{VISION_CONTEXT_START}\n{note[:MAX_NOTE_CHARS]}\n{VISION_CONTEXT_END}"


def main():
    parser = argparse.ArgumentParser(
        description="Describe an image as structured text for a text-only model "
        "(DeepSeek). Uses a configurable OpenAI-compatible vision model."
    )
    parser.add_argument("image_path", help="path to the image file (PNG/JPG/WEBP, <=8MB)")
    parser.add_argument("--question", "-q", default=None, help="optional user question to focus the analysis")
    parser.add_argument("--coords", action="store_true", help="also output visual element coordinates (0-1000 normalized boxes)")
    args = parser.parse_args()

    mime, data = load_image(args.image_path)
    config = get_runtime_config()
    key = cache_key(image_hash(data), args.question, args.coords, config)

    cache = read_cache()
    hit = cache["entries"].get(key)
    if hit and isinstance(hit.get("note"), str):
        print(format_output(hit["note"], args.coords))
        return

    note = call_vision_model(mime, data, args.question, args.coords, config)
    cache["entries"][key] = {"note": note, "coords": args.coords}
    if len(cache["entries"]) > 512:  # simple growth guard
        cache["entries"] = dict(list(cache["entries"].items())[-256:])
    write_cache(cache)

    print(format_output(note, args.coords))


if __name__ == "__main__":
    main()
