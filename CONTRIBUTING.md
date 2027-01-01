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
python3 -m unittest discover -s tests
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

## 6. 版本维护

每个 Skill 独立使用 `MAJOR.MINOR.PATCH` 版本号，记录在 `SKILL.md` 的 `metadata.version` 中，使用双引号。版本号描述 Skill 对外用途、输入约定、默认行为和输出约定的变化。

- PATCH 修复错误、澄清说明，保持已有行为兼容。
- MINOR 增加兼容能力或可选输出。
- MAJOR 删除已有能力，或不兼容地改变输入、默认行为或输出。

初始版本使用 `0.1.0`。在 `0.x` 阶段可通过 MINOR 表示不兼容变化，并在日志中明确说明。行为稳定后可发布 `1.0.0`。

每个 Skill 的 `CHANGELOG.md` 使用 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) 风格。开发期间记录在 `Unreleased` 下，准备发布时整理为 `## [0.2.0] - YYYY-MM-DD` 等版本标题，并同步更新版本号和 README 清单。已发布版本的内容保持不变，后续修复使用新版本。

## 7. 发布 Skill

1. 在 PR 中更新目标 Skill 的版本、日志和 README 版本。运行第 3 节校验，通过后合并到 `main`。
2. 在 GitHub Actions 中运行 **Release Skill**，分支选择 `main`，输入 Skill 目录名，例如 `code-uml`。
3. 工作流校验版本和日志，在所选提交创建 `code-uml/v0.1.0` 形式的标签，并创建附带该 Skill ZIP 包的 GitHub Release。
4. 检查 Release 的说明、标签及 ZIP 内容。其他 Skill 的版本不会随之变化。

工作流需要仓库允许 Actions 使用 `contents: write`，且标签保护规则允许该工作流创建发布标签。已有同名标签时工作流会停止。若标签已推送但创建 Release 失败，先核对标签指向的提交，再从该标签手动创建 Release 并上传对应提交的 ZIP。不要覆盖已发布标签。
