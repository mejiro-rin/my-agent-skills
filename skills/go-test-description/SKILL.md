---
name: go-test-description
description: 编写或整理 Go 测试时，为每个测试项补充准确的中文场景、意义、参数作用和断言说明。
metadata:
  version: "0.1.0"
---

# Go 测试中文描述

编写或修改 Go 测试文件时使用此 skill。目标不是逐行翻译代码，而是让测试名称、参数和断言能够独立说明“在什么情况下测试什么、为什么重要、哪些输入会影响行为”。

## 适用范围

- 新增或修改 `*_test.go`
- 为表驱动测试补充用例名、字段注释或期望值说明
- 为独立 `t.Run` 和复杂 setup 补充中文场景说明
- 为 mock、依赖注入参数、边界值、错误分支和副作用检查补充说明

## 执行流程

1. 阅读被测函数、相关类型和现有测试，确认真实业务规则和边界条件。
2. 识别测试中的前置状态、输入参数、期望状态、错误类型和副作用。
3. 为每个测试项补充三层说明：
   - 情况：触发该用例的输入或前置状态。
   - 预期：该用例应返回、拒绝或产生什么效果。
   - 意义：该用例防止哪类回归、约束或边界被破坏。
4. 优先保留项目已有的中文 `t.Run` 名称风格，只补充缺失或模糊的描述。
5. 修改后运行 `gofmt` 和覆盖变更文件最小范围的 `go test`。

## 描述规则

### 测试函数和子测试名

测试函数名仍使用 Go 常见的 `TestXxx` 格式。子测试名应直接描述场景与行为，不要只写“正常”“异常”或参数值。

推荐：

```go
{"第二个文件已存在时回滚前面已创建的文件"}
```

不推荐：

```go
{"异常"}
```

### 表格字段

为字段注释参数或期望值的用途，而不是重复字段名：

```go
tests := []struct {
	name      string
	args      []string // 用户传入的命令行参数
	wantMode  Mode      // args 应解析出的工作模式
	wantNames []string  // args 中应保留的模板名
	wantErr   bool      // 是否期望参数校验失败
}{
	{
		name:    "选项写在名称之后",
		args:    []string{"go", "-o"},
		wantErr: true,
	},
}
```

字段注释应说明：

- 参数值代表什么情况。
- 参数组合为何重要。
- `want` 表示的预期状态。
- 错误标志表示“应成功还是应失败”，以及失败属于哪个业务或校验分支。

### Setup 和辅助函数

只说明非直观的前置状态或依赖替换：

```go
// preset 模拟磁盘上已存在的文件，用于验证第二次创建时的回滚行为。
for rel, content := range tc.preset {
	// ...
}
```

不要为显而易见的代码添加注释：

```go
// 创建临时目录。
root := t.TempDir()
```

### 断言

断言信息应保留实际值和期望值，同时说明失败的影响：

```go
if got.Mode != tc.wantMode {
	t.Errorf("ParseGenArgs(%q) 的模式是 %v，期望 %v", tc.args, got.Mode, tc.wantMode)
}
```

可在附近补充只解释对齐关系的注释，例如成功分支不应返回部分结果：

```go
if tc.wantErr {
	if got != "" {
		t.Errorf("出错时不应返回部分结果，got %q", got)
	}
	return
}
```

## 中文描述模板

- 用例名：`{输入或前置条件}时应{预期行为}，以验证{覆盖意义}`
- 参数注释：`{参数名}：{代表的情况、取值约束或业务作用}`
- 期望值注释：`期望{状态或结果}，用于确认{被保护的行为}`
- 断言信息：保留 `got/want/err` 等关键数据，并用中文说明不一致意味着什么

完整用例示例：

```go
tests := []struct {
	name      string
	input     []string // 待解析的参数序列，包括合法参数和易误放置的选项
	wantMode  Mode      // 输入参数应解析出的生成模式
	wantNames []string  // 输入中应保留的模板名称
	wantErr   bool      // 是否应触发参数用法错误
}{
	{
		name:    "选项写在名称之后",
		input:   []string{"go", "-o"},
		wantErr: true,
	},
}

for _, tc := range tests {
	t.Run(tc.name, func(t *testing.T) {
		got, err := ParseGenArgs(tc.input)
		if tc.wantErr {
			if !errors.Is(err, ErrUsage) {
				t.Errorf("ParseGenArgs(%q) 返回的错误是 %v，期望 ErrUsage", tc.input, err)
			}
			return
		}
		// 成功分支的断言确认参数语法及解析结果不会静默丢失。
	})
}
```

## 编写限制

- 不把实现步骤写成测试意义，不写“调用一次函数后检查值”这类机械描述。
- 不为显而易见的变量赋值、临时目录创建或每次循环调用添加注释。
- 不逐字翻译参数名或字段名；只解释会影响行为的取值、约束和边界。
- 不扩大测试覆盖范围，不削弱现有断言，不依赖注释替代必要的断言。
- 不新增测试依赖和非测试辅助逻辑，除非被测试场景确实需要。

## 正反示例

正：

```go
{
	name:    "第二个文件已存在时回滚",
	preset:  map[string]string{"b.txt": "old"},
	files:   []string{"a.txt", "b.txt"},
	wantErr: true,
	want:    map[string]string{"b.txt": "old"},
}
```

反：

```go
{
	name:    "case2",
	preset:  map[string]string{"b.txt": "old"},
	files:   []string{"a.txt", "b.txt"},
	wantErr: true,
	want:    map[string]string{"b.txt": "old"},
}
```

正例说明了冲突发生的位置及回滚意义；反例无法帮助维护者理解失败分支、被保护状态和回归风险。

## 完成核验

修改完成后逐项检查：

- 每个独立测试或 `t.Run` 都能从名称理解被覆盖的场景。
- 表格的关键字段都有准确的参数、期望值或错误语义说明。
- 中文描述解释了测试意义，而非重复代码步骤。
- 正常、错误、边界、歧义、重复、回滚或副作用场景均保留原有覆盖。
- 断言仍能在失败时打印实际值、期望值或错误类别。
- 修改后已运行 `gofmt` 和最小范围的 `go test ./...` 或对应包测试。
