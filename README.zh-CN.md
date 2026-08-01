# DeepSeek Vision

**让纯文本大模型（如 DeepSeek）"看见"图片的开源 Agent Skill。**

[**English**](README.md) | [**简体中文**](README.zh-CN.md)

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3](https://img.shields.io/badge/Python-3-blue.svg)
![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)
![Skill](https://img.shields.io/badge/Agent%20Skill-Ready-orange.svg)

---

## 目录

1. [项目简介](#项目简介)
2. [为什么需要它](#为什么需要它)
3. [特性](#特性)
4. [快速开始](#快速开始)
5. [使用方法](#使用方法)
6. [配置说明](#配置说明)
7. [输出格式](#输出格式)
8. [作为 Agent Skill 使用](#作为-agent-skill-使用)
9. [运行测试](#运行测试)
10. [项目结构](#项目结构)
11. [常见问题](#常见问题)
12. [安全说明](#安全说明)
13. [开源协议](#开源协议)

---

## 项目简介

`deepseek-vision` 是一个**零依赖、跨平台**的工具，让纯文本大模型拥有"看图"能力。它调用 OpenAI 兼容的多模态视觉 API，将图片转换为**结构化的八字段文本描述**（`<vision-context>`），使主模型能够基于**真实的视觉信息**回答问题、分析内容、做出决策——而不是根据文件名或上下文去猜。

```
   你的图片 ──► describe.py ──► 视觉 API ──► <vision-context>
(PNG/JPG/WEBP)   (仅标准库)   (OpenAI 兼容)      八字段文本
                                                    │
                              纯文本模型（如 DeepSeek）回答 / 分析 / 决策
```

## 为什么需要它

纯文本大模型（如 DeepSeek）无法直接"看"图片，而视觉信息在真实任务中无处不在：网页截图、UI 设计稿、数据图表、游戏画面、产品海报……过去只能靠人工转述，或干脆放弃视觉任务。

DeepSeek Vision 用 4 步解决这个问题：

1. 你给出图片路径，以及可选的分析焦点（`--question`）；
2. 脚本将图片发送给 OpenAI 兼容的视觉端点（默认阿里云百炼 `qwen3.7-flash`，开启深度思考）；
3. 视觉模型返回固定结构的八字段描述，脚本以 `<vision-context>` 块输出；
4. 主模型（DeepSeek）基于该描述回答问题、执行分析或做出决策。

它既可以作为**独立的命令行工具**使用，也可以作为**标准 Agent Skill**（见 [`SKILL.md`](deepseek-vision/SKILL.md)），为 Qoder、Claude Code 等支持 Skill 机制的编码代理提供视觉能力。

## 特性

| 特性 | 说明 |
|---|---|
| **零依赖** | 仅使用 Python 3 标准库实现（`certifi` 为可选增强项） |
| **跨平台** | macOS / Linux / Windows 均提供一键启动脚本 |
| **服务商无关** | 兼容任意 OpenAI 兼容的 `chat/completions` 视觉端点，环境变量一键切换 |
| **深度思考** | 默认开启视觉模型深度思考模式，可随时关闭以降低成本 |
| **精准定位** | `--coords` 模式输出归一化边界框（0-1000），支持 UI 自动化点击、元素选取 |
| **智能缓存** | 相同图片 + 相同问题直接命中本地缓存，不重复调用 API，省钱又省时 |
| **结构化输出** | 固定八字段 + 可视化证据引用，最大限度降低幻觉风险 |
| **优雅失败** | API 不可用时输出明确的 `VISION_UNAVAILABLE: <reason>` 错误码，绝不伪造图片内容 |

## 快速开始

### 环境要求

- Python 3（仅标准库）
- 一个 OpenAI 兼容的多模态视觉 API Key（默认使用阿里云百炼 DashScope）

### 1. 克隆仓库

```bash
git clone https://github.com/mini-yifan/DeepSeek-Vision.git
cd DeepSeek-Vision
```

### 2. 配置 API Key

```bash
# 阿里云百炼（默认端点）
export VISION_API_KEY="sk-Your-API-Key"
```

> 兼容旧配置 `export DASHSCOPE_API_KEY="sk-Your-Bailian-Key"`；`VISION_API_KEY` 优先级更高。

### 3. 描述一张图片

**macOS / Linux：**

```bash
sh deepseek-vision/scripts/describe.sh /path/to/image.png
```

**Windows（CMD / PowerShell）：**

```bat
scripts\describe.cmd C:\path\to\image.png
```

## 使用方法

```bash
sh deepseek-vision/scripts/describe.sh <image_path> [--question "分析焦点或决策目标"] [--coords]
```

| 参数 | 说明 |
|---|---|
| `<image_path>` | 图片路径（绝对或相对路径；支持 PNG / JPG / WEBP，不超过 8MB） |
| `--question` / `-q` | 可选。分析焦点或决策目标，建议由你从当前任务中提炼；没有明确焦点时省略 |
| `--coords` | 可选。额外输出视觉元素边界框（归一化 0-1000 坐标），用于 UI 定位 / 点击任务 |

**示例——分析网页截图中的按钮：**

```bash
sh deepseek-vision/scripts/describe.sh /tmp/webpage.png --question "这个页面有哪些按钮，分别在哪里？"
```

> **跨平台约定**：macOS / Linux 一律使用 `sh scripts/describe.sh`，Windows 一律使用 `scripts\describe.cmd`。请勿直接调用 `python` / `python3` / `py -3`——启动脚本会在运行时自动选择 Python 3 解释器，且路径解析与当前工作目录无关。

## 配置说明

全部配置通过环境变量完成，无需任何配置文件。

| 变量 | 必填 | 说明 |
|---|---|---|
| `VISION_API_KEY` | 二选一 | 当前视觉服务的 API Key，优先于 `DASHSCOPE_API_KEY` |
| `DASHSCOPE_API_KEY` | 二选一 | 旧版兼容配置，用于默认的百炼端点 |
| `VISION_API_URL` | 否 | 完整的 OpenAI 兼容 `chat/completions` URL，默认为百炼端点 |
| `VISION_MODEL` | 否 | 视觉模型 ID，默认为 `qwen3.7-flash` |
| `VISION_THINKING` | 否 | 深度思考开关：`on` / `off`，默认为 `on` |
| `VISION_THINKING_PARAM` | 否 | 深度思考参数名，默认为 `enable_thinking` |
| `VISION_THINKING_ON_VALUE` | 否 | 开启深度思考时该参数的 JSON 值，默认为 `true` |
| `VISION_THINKING_OFF_VALUE` | 否 | 关闭深度思考时该参数的 JSON 值，默认为 `false` |

**切换到 OpenAI 或其他服务商：**

```bash
export VISION_API_URL="https://api.openai.com/v1/chat/completions"
export VISION_API_KEY="Your-API-Key"
export VISION_MODEL="Your-vision-model-name"
```

**如果服务商通过 `reasoning_effort` 控制推理强度：**

```bash
export VISION_THINKING_PARAM="reasoning_effort"
export VISION_THINKING_ON_VALUE="high"
export VISION_THINKING_OFF_VALUE="none"
```

## 输出格式

脚本输出一个 `<vision-context>` 块，包含固定八字段（字段标签固定为英文，内容默认使用中文）：

| 字段 | 含义 | 用途 |
|---|---|---|
| `image_overview` | 图片基础描述 | 快速了解图片是什么 |
| `visible_text` | 可见文本 / OCR 内容 | 读取截图中的文字、代码、标签 |
| `objects_and_layout` | 物体、位置、数量与关系 | 理解布局与结构 |
| `charts_or_data` | 图表 / 表格 / 数据细节（无则 `none`） | 数据分析 |
| `user_request` | 对当前分析目标的重述 | 确认视觉分析与当前任务一致 |
| `user_request_answer` | 基于图片对分析目标的回答 | 直接给出答案 |
| `evidence` | 支撑答案的视觉证据 | 判断可靠性 |
| `uncertainty` | 不清晰、被遮挡或猜测的内容 | 识别幻觉风险 |

`--coords` 模式会追加 `<visual-primitives>` 块输出坐标（xyxy 顺序，归一化 0-1000；像素换算：`pixel = 归一化值 / 1000 × 图片宽或高`）。

## 作为 Agent Skill 使用

`deepseek-vision` 同时是一个标准的 Agent Skill，为支持 Skill 机制的编码代理（Qoder、Claude Code 等）提供视觉能力：

| 文档 | 内容 |
|---|---|
| [`SKILL.md`](deepseek-vision/SKILL.md) | Skill 定义与使用工作流 |
| [`examples.md`](deepseek-vision/examples.md) | 典型使用示例（含完整输出样例） |
| [`reference.md`](deepseek-vision/reference.md) | 运行时配置、输出字段、缓存与故障排查 |

当代理任务涉及图片理解时，应通过本 Skill 获取描述——**绝不**根据文件路径、文件名或上下文猜测图片内容。

## 运行测试

项目附带单元测试（mock 网络请求，**无需真实 API Key**，可离线运行）：

```bash
cd deepseek-vision
python3 -m unittest discover -s tests -v
```

## 项目结构

```
.
├── deepseek-vision/              # Skill 本体
│   ├── SKILL.md                  # Skill 定义与使用工作流
│   ├── examples.md               # 使用示例与输出样例
│   ├── reference.md              # 运行时配置 / 输出字段 / 缓存 / 故障排查
│   ├── scripts/
│   │   ├── describe.py           # 核心脚本（仅 Python 3 标准库）
│   │   ├── describe.sh           # macOS / Linux 启动器
│   │   └── describe.cmd          # Windows 启动器
│   └── tests/
│       └── test_describe.py      # 单元测试
├── README.md                     # 本文档（英文版）
├── README.zh-CN.md               # README（简体中文版）
├── CHANGELOG.md                  # 变更日志
├── CONTRIBUTING.md               # 贡献指南
└── SECURITY.md                   # 安全说明
```

## 常见问题

| 现象 | 原因 | 解决办法 |
|---|---|---|
| `python: command not found` | 直接调用了平台无关的 Python 命令 | macOS/Linux 用 `sh scripts/describe.sh`，Windows 用 `scripts\describe.cmd` |
| `deepseek-vision: Python 3 was not found` | 系统没有可用的 Python 3 | 安装 Python 3 后重试 |
| `VISION_UNAVAILABLE: ... is not set` | 未配置 API Key | 设置 `VISION_API_KEY`（或旧版 `DASHSCOPE_API_KEY`） |
| `VISION_UNAVAILABLE: vision API HTTP 401` | Key 无效或已过期 | 在百炼控制台重新创建 Key |
| `VISION_UNAVAILABLE: vision API HTTP 429` | 触发限流或额度不足 | 稍后重试或检查账户余额 |
| `unsupported image format` | 图片不是 PNG / JPG / WEBP | 转换格式后重试（如 `sips -s format png in.jpg --out out.png`） |
| `image too large` | 图片超过 8MB | 压缩图片后重试 |

## 安全说明

- 脚本仅将图片发送到 `VISION_API_URL` 指定的视觉 API，**不会**在其他任何地方存储或上传图片。
- 缓存仅保存在本地 `~/.cache/deepseek-vision-cache.json`。
- 涉及敏感图片时，请删除缓存文件或进行一次性的分析。
- 发现安全漏洞，请遵循 [SECURITY.md](SECURITY.md) 的报告流程——**不要**在公开 issue 中透露漏洞细节。

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。你可以自由地使用、修改、分发和商用，只需保留版权声明与许可声明。

---

*为 DeepSeek 生态而生——如果你觉得它有用，欢迎给个 Star！*
