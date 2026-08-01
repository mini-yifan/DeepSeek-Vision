# DeepSeek Vision

**Give text-only LLMs (like DeepSeek) the ability to "see" images — as an open-source Agent Skill.**

[**English**](README.md) | [**简体中文**](README.zh-CN.md)

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3](https://img.shields.io/badge/Python-3-blue.svg)
![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)
![Skill](https://img.shields.io/badge/Agent%20Skill-Ready-orange.svg)

---

## Table of Contents

1. [What is DeepSeek Vision?](#what-is-deepseek-vision)
2. [Why You Need It](#why-you-need-it)
3. [Features](#features)
4. [Quick Start](#quick-start)
5. [Usage](#usage)
6. [Configuration](#configuration)
7. [Output Format](#output-format)
8. [Use as an Agent Skill](#use-as-an-agent-skill)
9. [Testing](#testing)
10. [Project Structure](#project-structure)
11. [FAQ](#faq)
12. [Security](#security)
13. [License](#license)

---

## What is DeepSeek Vision?

`deepseek-vision` is a zero-dependency, cross-platform tool that gives **text-only LLMs the ability to understand images**. It calls an OpenAI-compatible multimodal vision API to convert an image into a **structured 8-field text description** (`<vision-context>`), so the main model can answer questions, analyze content, and make decisions based on **real visual information** — never by guessing from file names or context.

```
Your image ──► describe.py ──► Vision API ──► <vision-context>
  (PNG/JPG/WEBP)   (std-lib)   (OpenAI-compatible)   8-field text
                                                        │
                                          Text-only model (e.g. DeepSeek)
                                          answers / analyzes / decides
```

## Why You Need It

Text-only LLMs (such as DeepSeek) cannot "see" images directly, yet visual information is everywhere: web screenshots, UI design drafts, data charts, game frames, product posters... Without this skill, visual tasks are either abandoned or passed to manual transcription.

DeepSeek Vision solves this in 4 steps:

1. You provide an image path and an optional analysis focus (`--question`).
2. The script sends the image to an OpenAI-compatible vision endpoint (default: Alibaba Cloud Bailian `qwen3.7-flash`, with deep thinking enabled).
3. The vision model returns a fixed 8-field structured description, printed as a `<vision-context>` block.
4. The main model (DeepSeek) reasons over that description to answer, analyze, or act.

It works both as a **standalone CLI tool** and as a **standard Agent Skill** (see [`SKILL.md`](deepseek-vision/SKILL.md)) that plugs into Skill-enabled coding agents such as Qoder and Claude Code.

## Features

| Feature | Description |
|---|---|
| **Zero dependencies** | Built on the Python 3 standard library only (`certifi` is an optional enhancement) |
| **Cross-platform** | One-click launchers for macOS, Linux, and Windows |
| **Provider-agnostic** | Works with any OpenAI-compatible `chat/completions` vision endpoint, switchable via environment variables |
| **Deep thinking** | Deep-thinking mode is on by default; toggle it off anytime to cut costs |
| **Precise localization** | `--coords` mode outputs normalized bounding boxes (0-1000) for UI automation and element picking |
| **Smart caching** | Identical image + question hits the local cache without calling the API again — saves money and latency |
| **Structured output** | Fixed 8 fields with explicit visual evidence to minimize hallucination risk |
| **Graceful failure** | Emits a clear `VISION_UNAVAILABLE: <reason>` code when the API is unreachable — never fabricates image content |

## Quick Start

### Prerequisites

- Python 3 (standard library only)
- An API key for an OpenAI-compatible multimodal vision endpoint (default: Alibaba Cloud Bailian / DashScope)

### 1. Clone the repository

```bash
git clone https://github.com/mini-yifan/DeepSeek-Vision.git
cd DeepSeek-Vision
```

### 2. Configure your API key

```bash
# Alibaba Cloud Bailian (default endpoint)
export VISION_API_KEY="sk-Your-API-Key"
```

> The legacy `export DASHSCOPE_API_KEY="sk-Your-Bailian-Key"` still works; `VISION_API_KEY` takes priority.

### 3. Describe an image

**macOS / Linux:**

```bash
sh deepseek-vision/scripts/describe.sh /path/to/image.png
```

**Windows (CMD / PowerShell):**

```bat
scripts\describe.cmd C:\path\to\image.png
```

## Usage

```bash
sh deepseek-vision/scripts/describe.sh <image_path> [--question "analysis focus or decision goal"] [--coords]
```

| Argument | Description |
|---|---|
| `<image_path>` | Path to the image file (absolute or relative; PNG / JPG / WEBP, up to 8MB) |
| `--question`, `-q` | Optional. The analysis focus or decision goal, refined from your current task; omit when you need a full picture |
| `--coords` | Optional. Additionally output bounding boxes of visual elements (normalized 0-1000) for UI positioning / clicking tasks |

**Example — analyze the buttons on a webpage screenshot:**

```bash
sh deepseek-vision/scripts/describe.sh /tmp/webpage.png --question "What buttons are on this page and where are they?"
```

> **Cross-platform convention:** always use `sh scripts/describe.sh` on macOS/Linux and `scripts\describe.cmd` on Windows. Never call `python`, `python3`, or `py -3` directly — the launchers select a Python 3 interpreter at runtime and resolve `describe.py` relative to their own location, so the working directory does not matter.

## Configuration

All configuration is done via environment variables — no config file needed.

| Variable | Required | Description |
|---|---|---|
| `VISION_API_KEY` | one of the two | API key for the current vision service; takes priority over `DASHSCOPE_API_KEY` |
| `DASHSCOPE_API_KEY` | one of the two | Legacy config for compatibility; used by the default Bailian endpoint |
| `VISION_API_URL` | No | Full OpenAI-compatible `chat/completions` URL; defaults to the Bailian endpoint |
| `VISION_MODEL` | No | Vision model ID; defaults to `qwen3.7-flash` |
| `VISION_THINKING` | No | Deep-thinking switch: `on` / `off`; defaults to `on` |
| `VISION_THINKING_PARAM` | No | Name of the deep-thinking parameter; defaults to `enable_thinking` |
| `VISION_THINKING_ON_VALUE` | No | JSON value when thinking is enabled; defaults to `true` |
| `VISION_THINKING_OFF_VALUE` | No | JSON value when thinking is disabled; defaults to `false` |

**Switch to OpenAI or another provider:**

```bash
export VISION_API_URL="https://api.openai.com/v1/chat/completions"
export VISION_API_KEY="Your-API-Key"
export VISION_MODEL="Your-vision-model-name"
```

**If your provider controls reasoning via `reasoning_effort`:**

```bash
export VISION_THINKING_PARAM="reasoning_effort"
export VISION_THINKING_ON_VALUE="high"
export VISION_THINKING_OFF_VALUE="none"
```

## Output Format

The script prints a `<vision-context>` block with these fixed 8 fields (labels are always in English; the content follows the language of your request, Chinese by default):

| Field | Meaning | Purpose |
|---|---|---|
| `image_overview` | Basic description of the image | Quickly understand what the image is |
| `visible_text` | Visible text / OCR content | Read text, code, and labels from screenshots |
| `objects_and_layout` | Objects, positions, counts, and relationships | Understand layout and structure |
| `charts_or_data` | Chart / table / data details (`none` if absent) | Data analysis |
| `user_request` | Restatement of the current analysis goal | Confirm alignment with the current task |
| `user_request_answer` | Answer to the goal based on the image | Direct answer |
| `evidence` | Visual evidence supporting the answer | Judge reliability |
| `uncertainty` | Unclear, occluded, or guessed content | Identify hallucination risks |

In `--coords` mode, an additional `<visual-primitives>` block is appended (xyxy order, normalized 0-1000). Pixel conversion: `pixel = normalized / 1000 × image width or height`.

## Use as an Agent Skill

`deepseek-vision` is also a standard Agent Skill that provides vision capability to Skill-enabled coding agents (Qoder, Claude Code, etc.):

| Document | What it covers |
|---|---|
| [`SKILL.md`](deepseek-vision/SKILL.md) | Skill definition and usage workflow |
| [`examples.md`](deepseek-vision/examples.md) | Typical usage examples with full output samples |
| [`reference.md`](deepseek-vision/reference.md) | Runtime config, output fields, caching, troubleshooting |

When an agent task involves image understanding, it must obtain the description through this skill — **never** guess image content from the file path, file name, or surrounding context.

## Testing

The repository ships with unit tests (network calls are mocked — no real API key required):

```bash
cd deepseek-vision
python3 -m unittest discover -s tests -v
```

## Project Structure

```
.
├── deepseek-vision/              # The skill itself
│   ├── SKILL.md                  # Skill definition and workflow
│   ├── examples.md               # Usage examples and output samples
│   ├── reference.md              # Runtime config / output fields / caching / troubleshooting
│   ├── scripts/
│   │   ├── describe.py           # Core script (Python 3 standard library only)
│   │   ├── describe.sh           # macOS / Linux launcher
│   │   └── describe.cmd          # Windows launcher
│   └── tests/
│       └── test_describe.py      # Unit tests
├── README.md                     # This document (English)
├── README.zh-CN.md               # README (Simplified Chinese)
├── CHANGELOG.md                  # Changelog
├── CONTRIBUTING.md               # Contribution guide
└── SECURITY.md                   # Security policy
```

## FAQ

| Symptom | Cause | Fix |
|---|---|---|
| `python: command not found` | Platform-specific Python commands called directly | Use `sh scripts/describe.sh` (macOS/Linux) or `scripts\describe.cmd` (Windows) |
| `deepseek-vision: Python 3 was not found` | No usable Python 3 on the system | Install Python 3 and run the launcher again |
| `VISION_UNAVAILABLE: ... is not set` | No API key configured | Set `VISION_API_KEY` (or legacy `DASHSCOPE_API_KEY`) |
| `VISION_UNAVAILABLE: vision API HTTP 401` | Invalid or expired key | Recreate the key in the Bailian console |
| `VISION_UNAVAILABLE: vision API HTTP 429` | Rate limited or out of quota | Retry later or check your balance |
| `unsupported image format` | Image is not PNG / JPG / WEBP | Convert the format (e.g. `sips -s format png in.jpg --out out.png`) |
| `image too large` | Image exceeds 8MB | Compress the image and retry |

## Security

- The script sends the image **only** to the vision API specified by `VISION_API_URL`; it is never stored or uploaded anywhere else.
- The cache lives only locally at `~/.cache/deepseek-vision-cache.json`.
- For sensitive images, delete the cache file or do a one-time analysis.
- To report a vulnerability, follow [SECURITY.md](SECURITY.md) — please do **not** disclose details in a public issue.

## License

This project is open-sourced under the [MIT License](LICENSE). You are free to use, modify, distribute, and commercialize it, as long as you retain the copyright and license notice.

---

*Made for the DeepSeek ecosystem — if you find it useful, give it a star!*
