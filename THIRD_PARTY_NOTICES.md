# Third-party notices

`fxm-deslop` is an original workflow: its `SKILL.md`, reference documents, and README files were written for this project. No source code, prompt text, or documentation from the projects below was copied or adapted verbatim.

They are credited because the design draws on ideas and practices they popularized. If you want to reuse or extend *their* material, their own licenses apply.

| Project | Repository | License | What influenced this skill |
| --- | --- | --- | --- |
| everything-claude-code / ECC (`refactor-clean`) | [affaan-m/ECC](https://github.com/affaan-m/ECC) | MIT | Static evidence before deletion; three-tier risk split; fixed removal order (dependencies → imports → exports → files); per-batch commit |
| Claude Code official plugins (`code-simplifier`, `pr-review-toolkit/comment-analyzer`) | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Apache-2.0 | Zero-behavior-change simplification; project-standards conformance; comment accuracy/completeness/longevity audit |
| Addy Osmani agent skills (`code-simplify`) | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | MIT | Clarity over cleverness; refusing "shorter at any cost"; nested-ternary and one-liner anti-patterns |
| oh-my-claudecode (`ai-slop-cleaner`) | [Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode) | MIT | Delete > add; six slop classes; branch-delta scoping (report outside the diff, do not edit); behavior lock by tests; writer/reviewer split |
| Sentry agent skills (`code-simplifier`) | [getsentry/skills](https://github.com/getsentry/skills) | Apache-2.0 | Practical simplification boundaries; before/after contrast examples |
| Vinta Software internal skills (`deslop-comments`) | [vintasoftware/vintasend](https://github.com/vintasoftware/vintasend) | MIT | Comment-only diff verification; negative/before-state framing; AI jargon replacement list; return-shape documentation |

Notes:

- **MIT** sources require preserving their copyright and permission notice only when *their* code or text is copied. This project does not copy them.
- **Apache-2.0** sources additionally require keeping a NOTICE file and marking modifications when their material is redistributed. This project does not redistribute their material.
- Concepts, workflows, and general engineering practices are not copyrightable; the concrete wording here is this project's own.

If you believe anything in this repository is too close to your work, open an issue and it will be revised or removed.
