# Changelog

本项目的所有重要变更都将记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/) 规范。

## [Unreleased]

### 计划中

- 支持更多图片格式（GIF、BMP、TIFF）
- 支持批量图片处理
- 提供 `pip install` 安装方式

## [1.0.0] - 2026-08-01

### 新增

- 首次开源发布。
- 核心脚本 `describe.py`：将图片转换为八字段结构化描述（`<vision-context>`），仅依赖 Python 3 标准库。
- 跨平台启动器：`describe.sh`（macOS / Linux）与 `describe.cmd`（Windows），运行时自动选择 Python 3 解释器。
- 支持 OpenAI 兼容的任意视觉端点，默认使用阿里云百炼 `qwen3.7-flash`。
- 环境变量配置体系：`VISION_API_KEY` / `DASHSCOPE_API_KEY` / `VISION_API_URL` / `VISION_MODEL` / `VISION_THINKING` 及深度思考参数映射。
- `--question` 参数：指定分析焦点或决策目标，支持中英文输出。
- `--coords` 参数：输出视觉元素归一化边界框（0-1000），支持 UI 自动化点击场景。
- 本地缓存：相同图片与问题命中缓存直接返回，上限 512 条，超出后保留最近 256 条。
- 优雅失败机制：API 不可用时输出 `VISION_UNAVAILABLE: <reason>`，杜绝伪造图片内容。
- Agent Skill 定义（`SKILL.md`）、使用示例（`examples.md`）、详细参考（`reference.md`）。
- 单元测试：覆盖默认配置、自定义服务商、深度思考开关、缓存键、响应解析与失败场景（无需真实 API Key）。
