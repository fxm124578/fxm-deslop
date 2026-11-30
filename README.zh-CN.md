# fxm-deslop

> **先删、有证据、零行为变更。** 一个面向 AI 协作开发仓库的 Agent Skill：清理多轮迭代后堆积的死代码、过度抽象、薄包装层与腐烂注释。

<div align="center">

🇨🇳 中文 | 🌐 [English](./README.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform](https://img.shields.io/badge/Platform-Claude%20Code%20|%20Codex%20|%20OpenCode%20|%20Proma-blue)]()

</div>

---

## 要解决的问题

AI 参与开发之后会留下一种很具体的债：没人调用的函数、只做转发的包装、吞掉异常的防御式 `try/catch`、复述代码的注释，以及模型留下的 `// Step 1:` 旁白。

常见的清理指令反而更危险。"帮我精简这个文件"往往顺手改了行为、删掉了看不懂缘由的分支，或者把唯一解释 workaround 的那条注释当噪音清掉。

**fxm-deslop 把清理当审计，不当重写。** 每个删除都要有证据，每批改动都要验证，对外可观察行为一律不变。

## 两种模式，看你说话自动判断

| 你说 | 模式 | 会发生什么 |
| --- | --- | --- |
| "做一次全仓代码治理""清理技术债""开个清理版本" | **全仓治理** | 只读扫描 → 分模块清理台账（问题、证据、L1/L2/L3、建议批次）→ 你确认范围 → 分批施工 |
| "这个文件太脏了""清理当前 diff""删掉 `src/api` 里的死代码" | **局部精修** | 同一套红线与取证，一轮聚焦清扫，不立台账 |

不用记参数，按你的表述判定。

## 三级风险分层

| 级别 | 典型内容 | 处理 |
| --- | --- | --- |
| **L1 安全** | 未使用私有函数/导入、注释掉的代码、复述代码的注释 | 直接删，删完验证 |
| **L2 谨慎** | 重复逻辑、深层嵌套、超长函数、冗余抽象、防御过度 | 一批一种手法，证明等价 |
| **L3 人工裁决** | 动态导入/反射、字符串路由、IPC/RPC/WebView 桥接、对外契约、配置入口、平台 workaround、生成代码 | **禁止自动删**，列清单交人 |

看不懂缘由的代码走**切斯特顿栅栏**：先查 `git log -L`、`git blame -w`、调用点、测试和上下文；查不清就进 L3，而不是进垃圾桶。

## 注释治理

注释是主角，不是边角料。

- **必删**：复述代码（`// 遍历用户列表`）、AI 过程旁白（`// 新增修复 xxx`）、被注释掉的旧实现、写在注释里的变更流水账、与实现脱节的描述。
- **必留**：非显而易见的 Why——业务规则、边界条件、性能取舍、跨模块契约、带 issue 号的平台坑、安全与并发不变量。
- **修正而非删除**：公共 API 注释与 docstring 和签名不一致时，改对，不要删掉。
- **不是注释**：`eslint-disable`、`# noqa`、`@ts-expect-error`、`@generated`、许可证头——按机器指令或法律文本对待。

## 执行护栏

1. **基线先行**：用 `git rev-parse --show-toplevel` 定边界，记录 HEAD，先跑通现有构建与测试；基线红就停手。
2. **证据优先**："未使用"必须来自 linter / 死代码工具或可复现的全仓搜索，不靠肉眼。
3. **范围是你碰过的文件**：局部模式只清本次会话或本分支实际改过的文件；读过不等于授权改，范围外的 slop 只报告不动手。
4. **先锁行为**：要重构的区域没有断言，就先补最窄的回归测试；补不了就标记"无回归保护"并按更高风险对待。
5. **一批一 diff、一提交**：注释、L1 删除、重复合并、L2 重构绝不混在一起；单批约 ≤300 行、≤10 文件。
6. **命中即回滚**：`scripts/comment_only_check.py` 用来证明注释批只动了注释。每批跑构建 + 测试（+ typecheck）；注释批还要确认 diff 里只有注释行。红了就回滚该批，不往前补。
7. **如实战报**：每次运行结束给出简明战报——改了什么、验证了什么、哪些 L3 留给人。

明确不做：需求变更、对外 API/协议变更、无关 bug 顺手修、文档与记忆同步（那是 `neat-s` 类技能）。

## 安装

### Claude Code

```bash
npx skills add fxm124578/fxm-deslop
# 或用本地克隆：
npx skills add ./fxm-deslop
```

### Codex

```bash
git clone https://github.com/fxm124578/fxm-deslop.git ~/.codex/skills/fxm-deslop
```

### Proma

放进工作区 `skills/`，或先装到本机真源再链接：

```bash
cp -r fxm-deslop ~/.agents/skills/fxm-deslop
```

任何读取带 YAML frontmatter 的 `SKILL.md` 的宿主都能用。

## 用法示例

```text
做一次全仓代码治理，先出清理台账给我确认
```

```text
这个文件注释太脏了，帮我清一遍，行为不能变
```

```text
把当前 diff 里的死代码和过度封装收一收，跑完测试再给我战报
```

产出：

- **全仓模式**：清理台账——模块、问题类型、证据、风险等级、建议动作、批次号。
- **每次运行**：战报——落地或回滚的批次、删减行数、注释清理/修正/保留数、验证命令与结果、待你裁决的 L3 清单。

## 文件结构

```text
fxm-deslop/
├── SKILL.md                       # 入口：模式路由、基线、分批、战报、红线
└── references/
    ├── risk-triage.md             # L1/L2/L3 判据、灰色地带裁决、取证方法
    ├── slop-patterns.md           # 六类 slop 判别 + 对照改法、AI 术语降噪
    ├── comment-rules.md           # 注释判定树、删/留/改对照、语言差异
    └── scan-commands.md           # 静态取证、基线验证、批次验收命令
scripts/
└── comment_only_check.py          # 零依赖：证明一批改动只动了注释
```

## 参考与致谢

`fxm-deslop` 是从零撰写的原创工作流，方法论上参考了若干公开项目（死代码分层、零行为变更精简、去 AI slop、注释审计）。未拷贝任何上游代码或文本。来源与许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 许可

MIT — 见 [LICENSE](LICENSE)。
