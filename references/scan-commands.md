# 静态取证与验证命令速查

原则：**项目自带的 lint / typecheck / test 命令永远优先**。先读 `package.json` `scripts`、`Makefile`、
`justfile`、`pyproject.toml`、`go.mod`、`Cargo.toml`、`.github/workflows/*`，再考虑下表通用工具。
工具缺失时**不要擅自全局限装**，先问用户或退回 `rg` 级证据。

## 0. 通用侦察

```bash
git rev-parse --show-toplevel          # 项目根（边界）
git status --short && git branch --show-current && git rev-parse --short HEAD   # 现场与回滚点
rg --files -g '!node_modules' -g '!.git' | sed -n '1,120p'                       # 文件地图
rg -n "TODO|FIXME|HACK|XXX|@deprecated" --stats                                  # 待办与废弃标记
```

注释量普查（粗口径，用于估算 diff 规模）：

```bash
rg -c --no-heading '^\s*(//|#|/\*|\*|\*/|<!--|--)' -g '!node_modules' -g '!dist' -g '!*.min.*'
```

## 1. TypeScript / JavaScript

```bash
# 类型与未使用检查（基线必跑）
npx tsc --noEmit                    # 或 pnpm tsc / 项目自带 typecheck 脚本

# 未使用代码（首选 knip，覆盖面最广）
npx knip                            # 汇总：未使用文件/导出/依赖/类型
npx knip --reporter compact
npx knip --include files,exports,dependencies,types
npx ts-prune                        # 备选：仅未使用导出（注意会报动态引用误报）

# 未使用变量/导入/不可达分支
npx eslint . --rule '{"no-unused-vars":"error","no-unreachable":"error","no-constant-condition":"error"}' --no-eslintrc --parser-options=ecmaVersion:latest,sourceType:module
# 项目已有 eslint 配置时直接： npx eslint . -f unix

# 已失效的忽略指令（删了不报错即可清理，需单独一批）
npx eslint . --report-unused-disable-directives

# 结构性指标（L2 线索：复杂度/层级/长度）
npx eslint . --rule '{"complexity":["warn",20],"max-depth":["warn",4],"max-lines-per-function":["warn",120]}' --no-eslintrc

# 重复代码与环依赖
npx jscpd --min-tokens 60 --reporters console src
npx madge --circular --extensions ts,tsx,js,jsx src

# 未使用依赖
npx depcheck
```

**JS/TS 动态引用敏感点（命中即 L3）**：

```bash
rg -n "import\(\s*[^'\"]|require\(\s*[^'\"]" -g '*.{js,ts,jsx,tsx,mjs,cjs}'
rg -n "window\[|globalThis\[|\[\s*['\"][a-zA-Z_]+['\"]\s*\]\s*\(|registerMethod|ipcMain|ipcRenderer|contextBridge|invoke\(" 
rg -n "router\.(get|post|add)|routes?\s*[:=]\s*\{" -g '*.{js,ts}'
```

## 2. Python

```bash
# 类型 / 未使用导入 / 未定义名（pyflakes 规则族）
ruff check .                        # F401 未用导入、F811 重复定义、F841 未用变量、F821 未定义名
ruff check . --select F401,F811,F841,F821,F823,ARG,B
ruff format --check .               # 格式基线

# 死代码（vulture，置信度是"提示"不是判决）
vulture . --min-confidence 80
vulture . --min-confidence 60        # 更低阈值只作线索，逐条人工确认

# 备选
pylint --disable=all --enable=W0611,W0612,W0613,unreachable .
mypy --warn-unused-ignores .
pyflakes .

# 复杂度（L2 线索）
radon cc -s -n C .                  # C 级以上（>=11）
```

**Python 动态引用敏感点**：

```bash
rg -n "getattr\(|setattr\(|globals\(\)\[|locals\(\)\[|importlib|__import__|eval\(|exec\(" -g '*.py'
rg -n "entry_points|register_|plugin|dispatch\(" -g '*.py'
rg -n "include_str|import_module" 
```

## 3. Go

```bash
go vet ./...
staticcheck ./...                   # U1000 未使用代码（含未导出函数/字段）
deadcode ./...                       # 官方 deadcode
gofmt -l .                          # 格式基线
golangci-lint run --enable unused,unusedwrite,ineffassign,unparam
```

## 4. Rust

```bash
cargo check --all-targets
cargo clippy --all-targets -- -W clippy::all -W dead_code -W unused
cargo udeps                         # 未使用依赖（需要 nightly）
cargo machete                       # 未使用依赖（稳定版可用）
```

## 5. Java / Kotlin / C#

```bash
./gradlew compileJava compileKotlin         # 基线
./gradlew detekt                            # Kotlin 复杂度/未使用
./gradlew spotbugsMain                      # 死代码与坏味道
mvn -q -DskipTests compile                  # Maven 基线
dotnet build -warnaserror:CS0168,CS0219     # 未使用变量/字段
dotnet format --verify-no-changes           # 格式基线
```

## 6. 其它语言 / 兜底

```bash
php -l file.php && phpstan analyse src --level max
rubocop --only Lint/UselessAssignment,Lint/UnusedMethodArgument,Lint/UnreachableCode
npm run lint && npm test               # 不认识的栈，先跑项目自带
```

## 7. 基线验证命令（每批必须重跑）

| 栈 | 构建 | 测试 | 类型 |
|---|---|---|---|
| Node | `npm run build` / `pnpm build` | `npm test` / `vitest run` / `jest` | `npx tsc --noEmit` |
| Python | `python -m build`（若打包） | `pytest -q` | `mypy .` / `pyright` |
| Go | `go build ./...` | `go test ./...` | 内置 |
| Rust | `cargo build` | `cargo test` | 内置 |
| Java | `./gradlew build` | `./gradlew test` | 内置 |
| .NET | `dotnet build` | `dotnet test` | 内置 |

无法跑测试的项目（无测试、无构建脚本）：至少跑 lint/typecheck，并在战报中写明"该项目无自动化测试，
验证依赖 typecheck + 人工 review"。

## 8. L3 取证三连

```bash
# 这段代码为什么存在
git log -L <start>,<end>:<file> --oneline --follow
git blame -w -C -C -L <start>,<end> <file>

# 这个名字还有谁在用（把源码外也搜进来）
rg -w "<name>" -g '!node_modules' -g '!.git' -g '!*.lock' -g '!dist'
rg -w "<name>" --glob '*.{json,yml,yaml,toml,ini,md,html,proto,graphql,sql,env*,sh,ps1}'
```

三段都拿不到结论 → 标 L3，理由写"无明确引用方且无历史记录，疑似预留/兼容代码"，交人裁决。

## 9. 批次级验证补充

```bash
# 本轮实际改动范围（局部模式的默认授权范围）
git diff --name-only && git status --short

# 注释批专用验收：去掉注释后，HEAD 版本与工作区版本必须逐字一致
strip='import re,sys;d=sys.stdin.read();d=re.sub(r"/\\*.*?\\*/","",d,flags=re.S);sys.stdout.write("\n".join(re.sub(r"(//|(?<![:\"\x27])#).*$","",l).rstrip() for l in d.splitlines()))'
git diff --name-only | while IFS= read -r f; do
  git show "HEAD:$f" 2>/dev/null | python -c "$strip" > /tmp/head.txt
  python -c "$strip" < "$f" > /tmp/work.txt
  if diff -q /tmp/head.txt /tmp/work.txt >/dev/null 2>&1; then echo "COMMENT-ONLY OK   $f"; else echo "CODE CHANGED      $f"; fi
done

# 每批一个提交前，确认没有把无关文件带进来
git diff --cached --stat
```

这是启发式检查：字符串里含 `#`、模板语法、多语言混合文件可能误报，报 `CODE CHANGED` 时看两眼 `git diff` 再结论；
但它能拦住最常见的“注释批悄悄改了逻辑”。

Python 项目用 `ruff check . --select RUF100` 查已失效的 `# noqa`；TypeScript 的 `@ts-expect-error`
若已无报错会由 `tsc` 直接报出，删前先跑一次 `--noEmit`。
