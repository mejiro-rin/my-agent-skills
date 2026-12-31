# 贡献指南

## 1. 创建分支

先确保本地 `main` 是最新状态：

```bash
git switch main
git pull --ff-only
```

按照变更类型创建分支：

- 新增完整的独立 Skill：`feat/<skill-name>`
- 为已有 Skill 增加新能力：`feat/<skill-name>-<topic>`
- 修复已有 Skill 的错误、过时规则或行为回归：`fix/<skill-name>-<topic>`
- 文档：`docs/<topic>`
- 自动化：`ci/<topic>`
- 仓库维护：`chore/<topic>`

一个主题使用一个分支。涉及多个相互独立的 Skill 时拆成多个分支。

示例：

```bash
git switch -c fix/go-test-description-assertions
```

## 2. 修改 Skill

- 每个 Skill 单独位于 `skills/<skill-name>/SKILL.md`
- YAML frontmatter 至少包含 `name` 和 `description`
- `name` 必须与目录名完全一致
- 保持说明具体、可执行和可核验
- 不提交无关的编辑器配置、缓存文件或临时产物

修改已有 Skill 时先阅读其适用范围和限制，确认是否应修复缺陷还是增加能力。

新增、删除或重命名 Skill 时，PR 作者必须同时更新 README 中的 Skills 列表。修改已有 Skill 仅在公开用途或入口发生变化时更新该列表。

## 3. 本地校验

运行仓库校验：

```bash
python3 scripts/validate_skills.py
```

若校验失败，修正文件后再提交。修改 Go 测试相关内容时，还应运行目标 Go 项目中最小范围的 `gofmt` 和 `go test`。

仓库的 GitHub Actions workflow 会在 PR 指向 `main` 时运行相同校验，并在合并后再次校验 `main`。Workflow 负责发现目录、frontmatter、名称和缓存文件等问题，不负责自动修改仓库。

## 4. 提交与推送

提交信息使用 Conventional Commits：

```text
feat(go-test-description): 增加表驱动测试场景
fix(go-test-description): 修正断言说明
docs(readme): 补充仓库使用说明
ci(skills): 增加自动校验
```

推送 topic 分支：

```bash
git push -u origin HEAD
```

然后创建到 `main` 的 Pull Request。

## 5. PR 核对

PR 必须说明：

- 变更目的
- 修改或新增的文件和 Skill
- 是否改变已有行为
- 校验及测试结果
- 需要重点人工确认的边界
- README 的 Skill 列表是否需要同步更新，以及已如何更新

合并方式使用 Squash merge，并在合并后删除 topic 分支。合并前应通过自动校验；维护者应为 `main` 启用分支保护，要求 PR 且状态检查通过后才能合并。
