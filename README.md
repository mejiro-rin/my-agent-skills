# my-agent-skills

mejiro-rin 的个人 Skill 仓库，用于集中维护可由 AI 编码助手加载的技能。

## Skill 清单

| Skill | 版本 | 用途 | 入口 |
| --- | --- | --- | --- |
| `code-uml` | 0.1.0 | 分析项目、模块、类型和方法，优先适配 Go，生成 Markdown 和 Mermaid UML 图 | [SKILL.md](./skills/code-uml/SKILL.md) |
| `go-test-description` | 0.1.0 | 编写或整理 Go 测试时补充准确的中文场景、意义、参数作用和断言说明 | [SKILL.md](./skills/go-test-description/SKILL.md) |

## 使用方式

将兼容 Skills 的客户端指向仓库的 `skills/` 目录，或直接加载对应目录中的 `SKILL.md`。具体安装方式取决于使用的客户端；仓库不假设所有客户端都采用相同的注册机制。

## 贡献规范

欢迎新增或修改 Skill。分支命名、提交格式、本地校验、PR 要求和合并规则见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

各 Skill 独立维护版本和变更日志。版本号记录于 `SKILL.md` 的 `metadata.version`，发布使用 `<skill-name>/v<version>` 标签。发布步骤见贡献指南。
