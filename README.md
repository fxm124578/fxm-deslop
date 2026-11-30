# fxm-deslop

> **Delete first, prove everything, change no behavior.** An Agent Skill for cleaning up source code that grew fat across many AI-assisted iterations — dead code, over-abstraction, thin wrappers, and rotten comments.

<div align="center">

🇨🇳 [中文](./README.zh-CN.md) | 🌐 English

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform](https://img.shields.io/badge/Platform-Claude%20Code%20|%20Codex%20|%20OpenCode%20|%20Proma-blue)]()

</div>

---

## The problem

Fast AI collaboration leaves a specific kind of debt: functions nobody calls, wrappers that only forward, defensive `try/catch` that swallows errors, comments that narrate the code instead of explaining it, and `// Step 1:` banners left behind by the model.

The usual cleanup prompts make it worse. "Simplify this file" quietly changes behavior, deletes a branch nobody understood, or removes the one comment that explained why a workaround exists.

**fxm-deslop treats cleanup as an audit, not a rewrite.** Every deletion needs evidence. Every batch is verified. Nothing changes observable behavior.

## Two modes, chosen from what you say

| You say | Mode | What happens |
| --- | --- | --- |
| "do a cleanup pass on this repo", "clear the tech debt", "open a cleanup release" | **Repo-wide** | Read-only scan → per-module cleanup ledger (issue, evidence, L1/L2/L3, suggested batch) → you confirm scope → batches |
| "this file is a mess", "clean up the current diff", "delete the dead code in `src/api`" | **Local** | Same red lines and evidence rules, one focused pass, no ledger ceremony |

No flags to memorize. The skill infers the mode from your request.

## Risk triage

| Level | Examples | Action |
| --- | --- | --- |
| **L1 — safe** | unused private functions, unused imports, commented-out blocks, comments that restate the code | delete, then verify |
| **L2 — careful** | duplicated logic, deep nesting, oversized functions, redundant abstraction, over-defensive error handling | refactor one technique per batch, verify equivalence |
| **L3 — human decision** | dynamic imports, reflection, string routes, IPC/RPC/WebView bridges, public contracts, config keys, platform workarounds, generated code | **never auto-deleted**, listed for you |

Suspicious code follows **Chesterton's Fence**: before touching something that looks pointless, the skill checks `git log -L`, `git blame -w`, call sites, tests, and surrounding context. If the reason cannot be established, the item goes to L3 instead of the trash.

## Comment policy

Comments are the point, not an afterthought.

- **Delete**: restating the code (`// loop over users`), AI process narration (`// Step 1:`), commented-out implementations, changelog-in-a-comment, descriptions that no longer match the code.
- **Keep**: non-obvious *why* — business rules, boundary conditions, performance trade-offs, cross-module contracts, platform hazards with issue numbers, security and concurrency invariants.
- **Fix, don't delete**: public API doc comments and docstrings that drifted from the signature. Stale documentation gets corrected, not erased.
- **Not comments at all**: `eslint-disable`, `# noqa`, `@ts-expect-error`, `@generated`, license headers — treated as machine instructions or legal text, never as noise.

## Safety rails

1. **Baseline first.** Establish the project root with `git rev-parse --show-toplevel`, record HEAD, run the existing build and tests. A red baseline stops the run.
2. **Evidence over intuition.** "Unused" must come from a linter/dead-code tool or a reproducible whole-repo search — never from eyeballing.
3. **Scope is what you touched.** A local pass only cleans files this session or this branch actually changed. Reading a file is not permission to rewrite it; slop found outside the diff gets reported, not edited.
4. **Behavior lock before restructuring.** If the area has no assertion, add the narrowest regression test first. If no test can be added, the item is reported as unprotected and treated as riskier.
5. **One batch, one diff, one commit.** Comments, L1 deletions, duplicate merges, and L2 restructuring never share a diff. Each batch is capped around 300 changed lines / 10 files.
6. **Verify or roll back.** `scripts/comment_only_check.py` proves a comment batch changed only comments. After every batch: build + tests (+ typecheck). A comment-only batch must also show a comment-only diff. Red means the batch is reverted, not patched forward.
7. **Report honestly.** Every run ends with a short battle report: what changed, what was verified, and every L3 item left for a human.

Explicitly out of scope: feature changes, public API or protocol changes, unrelated bug fixes, and documentation/memory syncing (that belongs to a `neat-s`-style skill).

## Install

### Claude Code

```bash
npx skills add fxm124578/fxm-deslop
# or from a local clone:
npx skills add ./fxm-deslop
```

### Codex

```bash
git clone https://github.com/fxm124578/fxm-deslop.git ~/.codex/skills/fxm-deslop
```

### OpenCode

Place the `fxm-deslop/` directory in your OpenCode skills path.

### Proma

Copy or link the directory into a workspace `skills/` folder:

```bash
cp -r fxm-deslop ~/.agents/skills/fxm-deslop
```

Any host that reads `SKILL.md` with YAML frontmatter will work.

## Usage

```text
做一次全仓代码治理，先出清理台账给我确认
```

```text
这个文件注释太脏了，帮我清一遍，行为不能变
```

```text
把当前 diff 里的死代码和过度封装收一收，跑完测试再给我战报
```

Outputs:

- **Repo-wide**: a cleanup ledger — module, issue type, evidence, risk level, suggested action, batch number.
- **Every run**: a battle report — batches landed or reverted, lines removed, comment counts (removed / fixed / kept), verification commands and results, and the L3 list awaiting your call.

## Files

```text
fxm-deslop/
├── SKILL.md                       # entry: mode routing, baseline, batches, report, red lines
└── references/
    ├── risk-triage.md             # L1/L2/L3 criteria, grey-zone decisions, evidence method
    ├── slop-patterns.md           # six slop classes + before/after fixes
    ├── comment-rules.md           # comment decision tree, delete/keep/fix examples, language notes
    └── scan-commands.md           # static evidence, baseline and batch verification commands
scripts/
└── comment_only_check.py          # zero-dependency: proves a batch changed only comments
```

## Prior art

`fxm-deslop` is an original workflow, written from scratch, that draws on ideas from several public projects — dead-code triage, zero-behavior-change simplification, AI-slop removal, and comment auditing. No upstream code or text was copied. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for sources and their licenses.

## License

MIT — see [LICENSE](LICENSE).
