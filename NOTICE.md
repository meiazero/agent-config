# Notice

This repository includes third-party skills, some of them modified. Each keeps
its original copyright and license, listed below.

| Skills | Source | License | Copyright | Changes |
| --- | --- | --- | --- | --- |
| `animate`, `find-animation-opportunities`, `mobile-feel`, `prototype`, `review-animations` | [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | Copyright (c) 2026 Emil Kowalski | Shortened descriptions. `review-animations` merges upstream `review-animations`, `improve-animations`, and `animation-performance` into one flow and folds the upstream audit catalog into `STANDARDS.md`. `animate`, `find-animation-opportunities`, and `prototype` add rules and drop references to skills not included here. All drop the fixed greeting. `mobile-feel` merges upstream `animate-expo` (as `EXPO.md` and `RECIPES.md`) and `mobile-native` (as `WEB.md`) under one router. |
| `database-architect` | [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates) | MIT | Copyright (c) 2025 Daniel (San) Ávila | Converted from a subagent to a skill: shortened description, dropped the `tools` and `model` fields and the role-play opening, and replaced hand-offs to agents not included here with an out-of-scope list. |
| `babysit-pr`, `file-pr`, `leaving-pr-comments` | [t3dotgg/tstack](https://github.com/t3dotgg/tstack) | MIT | Copyright (c) 2026 Theo Browne | `babysit-pr` drops the Macroscope and CodeRabbit guidance, adds the pre-push review, merge-commit, and worktree rules, and its `pr-wait` `ready` mode no longer waits for Greptile or Macroscope on PRs where neither has appeared. `file-pr` adds the owner's branch, pre-push review, `Closes`/`Depends on`, and written-by rules, and a section on capturing screenshots or recordings, optimizing images to WebP and videos to VP9 WebM, and uploading them with `gh --attach`. `leaving-pr-comments` shortens the description, asks for English comments, and documents `gh pr comment --attach`. |
| `humanizer` | [blader/humanizer](https://github.com/blader/humanizer) | MIT ([`skills/humanizer/LICENSE`](skills/humanizer/LICENSE)) | Copyright (c) 2025 Siqi Chen | Shortened description. Synced patterns with the 13 November 2026 version of Wikipedia's page and fixed examples that invented facts (v2.12.1, 40 patterns). |
| `orx-figures` | [alphaXiv/OpenResearch](https://github.com/alphaXiv/OpenResearch) | MIT | Copyright (c) 2026 alphaXiv | Shortened description, skill paths made relative. Adds integrity, honest-encoding, venue, and web-delivery rules adapted from K-Dense `scientific-visualization` (MIT, Copyright (c) 2025 K-Dense Inc.). Replaced host-specific file-citation tags with a neutral placement rule, fixed audit and log-tick bugs, and made the TikZ preamble use TeX Gyre Heros. |
| `security-audit` | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | MIT | Copyright (c) 2025-2026 Cloudflare, Inc. | Shortened description. Clarified one-entry traces, block references, and the POSIX host requirement. |
| `scientific-writing` | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | MIT | Copyright (c) 2025 K-Dense Inc. | Rewritten for LaTeX empirical software engineering and ML writing: draft and audit modes, provenance tables, and grep-based pre-submission checks. Keeps the upstream integrity principles (no fabrication, evidence binding, scientific fidelity); the scripts, registries, and clinical reporting references were removed. Adds `references/abnt_ufc.md` for PT-BR ABNT documents. The audit's core-claim severity, counter-check before reporting, and per-contribution novelty search are adapted from [gulucaptain/Best-Paper-Review-Skill](https://github.com/gulucaptain/Best-Paper-Review-Skill) (MIT, Copyright (c) 2026 the contributors of Best-Paper-Review-Skill); no text or scripts were copied. |
| `prune-tests` | [caldoai/skills](https://github.com/caldoai/skills) | MIT | Copyright (c) 2026 Maze | Adds a `Use when` trigger, a `<number>`/`all` limit, a flag-then-approve table with a `Delete`/`Rewrite`/`Keep` action per test, a baseline test run before pruning, and a test, lint, and typecheck run after. |
| `untangle-codebase` | [caldoai/skills](https://github.com/caldoai/skills) | MIT | Copyright (c) 2026 Maze | Model-invocable, with a refactor and migration trigger. The problem list becomes a ranked map in `docs/refactor-map.md`, approved by the user and committed to the default branch before any fix, replacing the decision-log example with a map format. Adds a Resume step that continues from the map, a migration section, one PR per independent fix, test, lint, and typecheck runs after each fix, and hands the comment and test criteria to `remove-dumb-comments` and `prune-tests`. Drops the principle labels, the leverage tip, and the Git tip, whose evidence moved into the mapping step. |
| `screen-states`, `design-critique`, and rules in `prototype` | [diego3g/craft](https://github.com/diego3g/craft) | MIT | Copyright (c) 2026 Diego Fernandes | `screen-states` and `design-critique` are upstream `craft-states` and `craft-critique`, renamed and with `Use when` descriptions. They keep only the HTML and Figma adapters, make `DESIGN.md` optional, and replace hand-offs to `craft-system` with a list-and-approve stop for shared pieces. The HTML adapter renders a running app without starting its server, and `design-critique` reports in the reply and points full motion reviews to `review-animations`. `screen-states` runs `design-critique` as its self-check. `prototype` takes `craft-explore`'s Current entry, recommendation first, same-fidelity variants, a bolder variant, banned axes, and restating the problem after a full rejection. Dropped: the `using-craft` router and its SessionStart hook, `craft`, `craft-setup`, `craft-system`, `craft-sync`, and the Paper and pen.dev adapters. |
| `agilespec` | [mtov/AgileSpec](https://github.com/mtov/AgileSpec) | MIT | Copyright (c) 2026 (the license names no holder; the repository is by Marco Tulio Valente) | Turns the three upstream prompts (specification, implementation, consolidation) into one skill with `setup`, `specify`, `implement`, `consolidate`, and `publish` modes, one file per mode, and keeps the upstream layout and Specification Alignment Loop. Adds `decisions.md`, an index that binds ADRs stored outside the repo to the paths they constrain and to ADR-tagged comments; ADR drafts with provisional ids, binding checks during consolidation, and a `publish` mode that swaps in the team's id; a line in the repo's agent instruction files; story folders named by GitHub issue; size limits; an optional glossary; a story and requirements check before specifying; and an interview. The interview is adapted from `grilling` and the three ADR criteria from `domain-modeling` in [mattpocock/skills](https://github.com/mattpocock/skills) (MIT, Copyright (c) 2026 Matt Pocock); no text was copied. |
| `python-style-guide` | [A Guide of Best Practices for Python](https://gist.github.com/ruimaranhao/4e18cbe3dad6f68040c32ed6709090a3) | Not stated by the source | Rui Maranhao ([@ruimaranhao](https://github.com/ruimaranhao)) | Adapted, then cut to the rules a linter cannot enforce. |

## Ideas from books

`architecture-review`, `legacy-change`, `public-api-change`, `agents-md-audit`, the UML guidance in `engineering-docs`, and the story and requirements check in `agilespec` are original text built on ideas from two books by Marco Tulio Valente: [Engenharia de Software Moderna](https://engsoftmoderna.info/) (chapters 2, 3, 4, 5, 6, 7, and 8) and [Fundamentos de Manutenção de Software](https://manutencaosoftware.org/) (chapters 2, 3, 4, 5, 8, and 10). Both are licensed for personal use only, without redistribution or modification, so no text from them is copied here.

## Ideas from other skills

The three checks beyond the diff in `file-pr`'s pre-push review are original text built on ideas from `pr-audit` in [akitaonrails/my-skills](https://github.com/akitaonrails/my-skills). That repository states no license, so no text from it is copied here.

## MIT License

The following text applies to each MIT-licensed entry above, with that entry's
copyright line.

```text
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
