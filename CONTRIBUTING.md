# 贡献指南

感谢你对 `deepseek-vision` 的关注与贡献！无论是修复 Bug、改进文档、优化性能，还是提出新特性建议，我们都欢迎。

请阅读并遵守本指南，这能让协作更顺畅。

## 快速开始

1. **Fork 本仓库**，并克隆到本地：

   ```bash
   git clone https://github.com/<your-username>/deepseek-vision.git
   cd deepseek-vision
   ```

2. **创建功能分支**（建议以功能或修复命名）：

   ```bash
   git checkout -b feat/your-feature-name
   # 或
   git checkout -b fix/your-bug-name
   ```

3. **开发环境要求**：Python 3，无第三方依赖（核心脚本仅使用标准库）。

## 运行测试

提交前请确保测试全部通过：

```bash
cd deepseek-vision
python3 -m unittest discover -s tests -v
```

测试使用 mock 模拟网络请求，**不需要**真实的 API Key，可离线运行。

## 代码规范

- 遵循 [PEP 8](https://peps.python.org/pep-0008/) 风格指南，保持代码整洁、可读。
- 新增公开函数/环境变量时，请同步更新文档：
  - 行为逻辑变更 → 更新 `deepseek-vision/SKILL.md` 与 `deepseek-vision/reference.md`
  - 新增使用示例 → 补充到 `deepseek-vision/examples.md`
  - 环境变量或配置变更 → 同步更新根目录 `README.md`
- 保持跨平台兼容：所有平台相关逻辑必须同时处理 macOS / Linux / Windows（参考 `scripts/describe.sh` 与 `scripts/describe.cmd`）。
- 新增功能必须附带相应的单元测试。

## 提交信息规范

使用 [Conventional Commits](https://www.conventionalcommits.org/zh-hans/) 风格：

```text
feat: 新增批量图片处理支持
fix: 修复 Windows 下路径解析失败的问题
docs: 补充 --coords 坐标换算示例
test: 增加缓存失效场景的测试
refactor: 重构缓存读取逻辑
```

## 提交 Pull Request

1. 在提交前，先同步上游最新代码，解决可能的冲突。
2. 确保所有测试通过，且你的改动遵循了[代码规范](#代码规范)。
3. 提交 PR 时请清晰描述：
   - 改动内容与动机
   - 相关 issue 编号（如有）
   - 测试执行结果
4. PR 将被评审，评审意见会直接回复在 PR 中，请保持关注并及时回复。

## 报告 Bug / 提出建议

- 请先搜索 [Issues](https://github.com/<your-username>/deepseek-vision/issues) 确认是否已有相同问题。
- 报告 Bug 时请包含：复现步骤、期望行为、实际行为、环境信息（操作系统、Python 版本）。
- 安全漏洞**不要**通过公开 issue 报告，请遵循 [SECURITY.md](SECURITY.md) 的流程。

## 行为准则

- 尊重每一位贡献者，保持友善、专业的交流。
- 讨论聚焦于技术与代码，避免无关争论。
- 对他人代码的改进建议请给出理由，鼓励建设性反馈。
