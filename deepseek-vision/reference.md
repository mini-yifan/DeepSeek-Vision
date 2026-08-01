# Reference: deepseek-vision details

## The 8-field structure

The `<vision-context>` block emitted by the script contains the following fixed fields (field labels are always English; the field content follows the language of the user's request, Chinese by default):

| Field | Meaning | Purpose |
|---|---|---|
| image_overview | Basic description of the image | Quickly understand what the image is |
| visible_text | Visible text / OCR content | Read text, code, and labels from screenshots |
| objects_and_layout | Objects, positions, counts, and relationships | Understand layout and structure |
| charts_or_data | Chart / table / data details (use `none` if absent) | Data analysis |
| user_request | Restatement of the current analysis goal or request | Confirm that the visual analysis aligns with the current task |
| user_request_answer | Answer to the current analysis goal or request based on the image | Direct answer |
| evidence | Visual evidence supporting the answer | Judge reliability |
| uncertainty | Unclear, occluded, or guessed content | Identify hallucination risks |

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `VISION_API_KEY` | one of the two | API key for the current vision service; takes priority over `DASHSCOPE_API_KEY` |
| `DASHSCOPE_API_KEY` | one of the two | Legacy config for compatibility; used by the default Bailian endpoint |
| `VISION_API_URL` | No | Full OpenAI-compatible `chat/completions` URL; defaults to the Bailian endpoint |
| `VISION_MODEL` | No | Vision model ID; defaults to `qwen3.7-flash` |
| `VISION_THINKING` | No | `on` or `off`; defaults to `on` |
| `VISION_THINKING_PARAM` | No | Name of the deep-thinking parameter; defaults to `enable_thinking` |
| `VISION_THINKING_ON_VALUE` | No | JSON value when thinking is enabled; defaults to `true` |
| `VISION_THINKING_OFF_VALUE` | No | JSON value when thinking is disabled; defaults to `false` |

Example configuration:

```bash
export VISION_API_URL="https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
export VISION_API_KEY="sk-Your-API-Key"
export VISION_MODEL="qwen3.7-flash"
export VISION_THINKING="on"
```

The legacy Bailian configuration still works:

```bash
export DASHSCOPE_API_KEY="sk-Your-Bailian-Key"
```

Example with OpenAI or another provider:

```bash
export VISION_API_URL="https://api.openai.com/v1/chat/completions"
export VISION_API_KEY="Your-API-Key"
export VISION_MODEL="Your-vision-model-name"
```

If the provider does not use `enable_thinking`, map it to its own parameter:

```bash
export VISION_THINKING_PARAM="reasoning_effort"
export VISION_THINKING_ON_VALUE="high"
export VISION_THINKING_OFF_VALUE="none"
```

## --coords coordinate format

`--coords` mode additionally outputs a `<visual-primitives>` block, one element per line:

```
- v1 | type: box | box: [x1, y1, x2, y2] | ref: short label | confidence: 0.95 | grounding: native
```

- Coordinates are normalized to 0-1000 by image width/height (xyxy order)
- Convert to pixels: `pixel = normalized / 1000 * image width or height`
- Use cases: UI click positioning, element selection, game object localization

## Caching

- Cache file: `~/.cache/deepseek-vision-cache.json`
- Cache key: image content sha256 + user question + coords flag + API URL + model + thinking config
- A second call with the same image and question hits the cache directly and does not call the vision model again (saves money and latency)
- Cache limit is 512 entries; beyond that, the most recent 256 entries are kept
- When the image content changes (different hash), the entry is invalidated automatically

## Common issues

| Symptom | Cause | Fix |
|---|---|---|
| `python: command not found` or `python3: command not found` | Platform-specific Python commands called directly | On macOS/Linux use `sh scripts/describe.sh ...`; on Windows use `scripts\\describe.cmd ...` |
| `deepseek-vision: Python 3 was not found` | No usable Python 3 on the system | Install Python 3 and run the launcher again |
| `VISION_UNAVAILABLE: VISION_API_KEY or DASHSCOPE_API_KEY is not set` | No key configured | Set `VISION_API_KEY` for the current provider, or use the legacy `DASHSCOPE_API_KEY` |
| `VISION_UNAVAILABLE: vision API HTTP 401` | Invalid/expired key | Recreate the key in the Bailian console |
| `VISION_UNAVAILABLE: vision API HTTP 429` | Rate limited or out of quota | Retry later or check the balance |
| `VISION_UNAVAILABLE: vision API timeout` | Slow network / busy service | Retry later |
| `VISION_UNAVAILABLE: vision API returned invalid JSON` | The endpoint is not a compatible Chat Completions URL, or the service returned an error page | Check `VISION_API_URL` and the provider API docs |
| `unsupported image format` | The image is not PNG/JPG/WEBP | Convert the format (e.g. `sips -s format png in.jpg --out out.png`) |
| `image too large` | Larger than 8MB | Compress the image and retry |

## Security notes

- The script sends the image to the vision API specified by `VISION_API_URL`; it does not store or upload the image anywhere else
- The cache is stored only locally in `~/.cache/`
- For sensitive images, delete the cache file or use a one-time analysis
