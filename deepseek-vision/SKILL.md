---
name: deepseek-vision
description: Describe the content of images, screenshots, UI designs, charts, game frames, and posters as structured text for text-only models. Use when the task involves an image file path, when the user asks to look at or understand an image, or when visual information is needed for decision-making. Trigger terms: image, screenshot, picture, 图片, 截图, 图像, 画面, 设计稿, UI, 图表, 海报.
---

# Image Visual Understanding

This skill analyzes images, screenshots, UI design drafts, charts, game frames, and posters, converting visual content into structured text so that the main text-only model (e.g., DeepSeek) can answer questions, analyze content, or make decisions.

## Hard Rules

- Any task that involves understanding an image MUST obtain the image description through this skill. NEVER guess image content from the file path, file name, or surrounding context.
- The script outputs a structured `<vision-context>` description. Base all answers and decisions solely on the visual content in it.
- If the script output contains `VISION_UNAVAILABLE` or the exit code is non-zero, MUST clearly tell the user that the image content could not be obtained and why. NEVER fabricate what the image shows.

## Usage

macOS/Linux:

```bash
sh scripts/describe.sh <image_path> [--question "analysis focus or decision goal"] [--coords]
```

Windows CMD or PowerShell:

```bat
scripts\describe.cmd <image_path> [--question "analysis focus or decision goal"] [--coords]
```

## Cross-Platform Command Rules

- NEVER call `python`, `python3`, or `py -3` directly.
- On macOS/Linux, ALWAYS call `sh scripts/describe.sh`.
- On Windows, ALWAYS call `scripts\describe.cmd`.
- Both launchers select a Python 3 interpreter at runtime and resolve `describe.py` relative to their own location, so the current working directory does not matter.
- Do NOT try one command and then switch after it fails; choose the launcher for the detected OS and run it once.

## Arguments

- `<image_path>`: path to the image file (absolute or relative, PNG/JPG/WEBP, <=8MB)
- `--question`: optional. Provide the analysis focus or decision goal, refined by you from the current task; it does not need to be the user's verbatim words. Omit it when there is no clear focus and you need a full picture of the image.
- `--coords`: optional. Additionally output bounding boxes of visual elements (normalized 0-1000) for UI positioning/clicking tasks.

## Workflow

1. Determine the image path that needs to be understood.
2. Run the script; when there is a clear analysis focus or decision goal, pass your refined content via `--question`; omit it when you need a general understanding.
3. Read the 8 fields in the `<vision-context>` output.
4. Answer the user or continue decision-making based on the description; when precise positions are needed, refer to the `<visual-primitives>` coordinates.

## Examples

```bash
sh scripts/describe.sh /tmp/screenshot.png --question "Identify the main buttons on the page and their positions"
```

Windows example:

```bat
scripts\describe.cmd C:\Temp\screenshot.png --question "Identify the main buttons on the page and their positions"
```

See [examples.md](examples.md) for output examples.

## More Information

- Runtime configuration, output fields, caching, and troubleshooting: see [reference.md](reference.md)
- Typical usage examples: see [examples.md](examples.md)
