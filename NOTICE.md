# Notice

This repository includes third-party skills, some modified. Each keeps its original copyright and license:

| Skills | Source | License | Copyright | Changes |
| --- | --- | --- | --- | --- |
| `find-animation-opportunities`, `prototype`, `review-animations` | [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | Copyright (c) 2026 Emil Kowalski | Shortened descriptions and dropped the fixed greeting. `review-animations` merges upstream `review-animations`, `improve-animations`, and `animation-performance` into one flow, splits the audit/plan workflow into `IMPROVE.md`, and folds the audit catalog into `STANDARDS.md`. `find-animation-opportunities` and `prototype` add rules and remove references to omitted skills. |
| `database-architect` | [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates) | MIT | Copyright (c) 2025 Daniel (San) Ávila | Converted from a subagent to a skill: shortened description, dropped `tools`, `model`, and the role-play opening, and replaced hand-offs to omitted agents with an out-of-scope list. |
| `babysit-pr`, `file-pr`, `leaving-pr-comments` | [t3dotgg/tstack](https://github.com/t3dotgg/tstack) | MIT | Copyright (c) 2026 Theo Browne | `babysit-pr` drops Macroscope and CodeRabbit guidance, adds post-push review, merge-commit, and worktree rules, and `pr-wait` `ready` mode persists detected gating bots across pushes and waits for all detected gating bots (Greptile, Macroscope) on the current head. `file-pr` adds owner branch, post-push review, `Closes`/`Depends on`, written-by, and `scripts/check-pr` rules, plus screenshot/recording capture, WebP/VP9 WebM optimization, and `gh --attach` uploads. `leaving-pr-comments` shortens the description and documents `gh pr comment --attach`. |
| `humanizer` | [blader/humanizer](https://github.com/blader/humanizer) | MIT ([`skills/humanizer/LICENSE`](skills/humanizer/LICENSE)) | Copyright (c) 2025 Siqi Chen | Shortened description. Synced patterns with the 13 November 2026 Wikipedia revision and fixed examples with invented facts (v2.12.1, 40 patterns). Split the 40-pattern catalog into `PATTERNS.md` for progressive disclosure and added `scripts/tells.py` for deterministic mechanical checks. |
| `orx-figures` | [alphaXiv/OpenResearch](https://github.com/alphaXiv/OpenResearch) | MIT | Copyright (c) 2026 alphaXiv | Shortened description and made skill paths relative. Added integrity, honest-encoding, venue, and web-delivery rules adapted from K-Dense `scientific-visualization` (MIT, Copyright (c) 2025 K-Dense Inc.). Replaced host-specific citation tags with a neutral placement rule, fixed audit and log-tick bugs, and switched the TikZ preamble to TeX Gyre Heros. |
| `security-audit` | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | MIT | Copyright (c) 2025-2026 Cloudflare, Inc. | Shortened description. Clarified one-entry traces, block references, and the POSIX host requirement. Split full-audit setup and planning into `FULL-AUDIT.md` for progressive disclosure. |
| `scientific-writing` | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | MIT | Copyright (c) 2025 K-Dense Inc. | Rewritten for LaTeX empirical software engineering and ML writing with draft/audit modes, provenance tables, and grep-based pre-submission checks. Keeps upstream integrity principles (no fabrication, evidence binding, scientific fidelity); removed scripts, registries, and clinical reporting references. Added `references/abnt_ufc.md` for PT-BR ABNT documents. Core-claim severity, pre-report counter-checks, and per-contribution novelty search are adapted from [gulucaptain/Best-Paper-Review-Skill](https://github.com/gulucaptain/Best-Paper-Review-Skill) (MIT, Copyright (c) 2026 the contributors of Best-Paper-Review-Skill); no text or scripts were copied. `scripts/verify_citations.py` and the status table in `references/citation_styles.md` come from `citation-verification` in [KalarisLabs/research-agent-skills](https://github.com/KalarisLabs/research-agent-skills) (MIT, Copyright (c) 2026 Kalaris Labs); the script drops `--annotate` (in-file `% UNVERIFIED` markers) and the `CROSSREF_MAILTO` contact header, and its offline tests are adapted from upstream. `scripts/bib_lint.py` comes from upstream `bibtex-hygiene`, minus `--fix` (it could overwrite or corrupt the source `.bib`), plus BibLaTeX aliases, `crossref` inheritance, hidden `@comment` blocks, Unicode title matching, and nested-brace acronym checks. `references/reviewer_response.md` and `references/availability_statements.md` are condensed from upstream `rebuttal-and-response-to-reviewers` and `reproducibility-statement`, dropping clinical and journal-specific requirements and adding provenance-table and author-confirmation rules. The five-move abstract, title, and keyword guidance in `references/paper_structure.md`, the claims-before-words pass in `references/writing_principles.md`, `references/peer_review.md`, and the draft-first rule in `SKILL.md` are condensed from upstream `abstract-and-title`, `unslop-academic-writing`, `peer-review`, and `ml-paper-writing`; no scripts were copied, and the referee guide keeps upstream's confidentiality rules without its intake tooling. |
| `screen-states`, `design-critique`, and rules in `prototype` | [diego3g/craft](https://github.com/diego3g/craft) | MIT | Copyright (c) 2026 Diego Fernandes | `screen-states` and `design-critique` rename upstream `craft-states` and `craft-critique` with `Use when` descriptions, keep only HTML and Figma adapters, make `DESIGN.md` optional, and replace `craft-system` hand-offs with a list-and-approve stop for shared pieces. The HTML adapter renders a running app without starting its server; `design-critique` reports inline and sends full motion reviews to `review-animations`; `screen-states` uses `design-critique` as its self-check. `prototype` adopts `craft-explore`'s Current entry, recommendation first, same-fidelity variants, a bolder variant, banned axes, and problem restatement after full rejection. Dropped: `using-craft` and its SessionStart hook, `craft`, `craft-setup`, `craft-system`, `craft-sync`, and the Paper and pen.dev adapters. |
| `agilespec` | [mtov/AgileSpec](https://github.com/mtov/AgileSpec) | MIT | Copyright (c) 2026 (no holder named; repository by Marco Tulio Valente) | Merges the three upstream prompts (specification, implementation, consolidation) into one skill with five modes (`setup`, `specify`, `implement`, `consolidate`, `publish`), one file per mode, keeping the upstream layout and Specification Alignment Loop. Adds `decisions.md` to bind external ADRs to constrained paths and ADR-tagged comments; provisional-ID ADR drafts, binding checks during consolidation, and `publish` to swap in team IDs; a repo agent-instruction line; GitHub-issue story folders; size limits; an optional glossary; a pre-specify story/requirements check; and an interview adapted from `grilling` plus three ADR criteria adapted from `domain-modeling` in [mattpocock/skills](https://github.com/mattpocock/skills) (MIT, Copyright (c) 2026 Matt Pocock); no text was copied. |
| Merge risk section in `review-pr` | [warpdotdev/common-skills](https://github.com/warpdotdev/common-skills/blob/main/.agents/skills/merge-risk/SKILL.md), which credits `pr` in [mattpocock/skills](https://github.com/mattpocock/skills) | MIT | Copyright (c) 2026 Denver Technologies, Inc.; Copyright (c) 2026 Matt Pocock | Keeps the five `merge-risk` categories and three verdicts, rewritten as a table. Replaces the weighted score, which could rate an irreversible change low, with fixed rules, and has a subagent that did not write the code do the rating. |

## Ideas from books

`architecture-review`, `legacy-change`, `public-api-change`, `agents-md-audit`, the UML guidance in `engineering-docs`, and the story/requirements check in `agilespec` are original text based on ideas from two books by Marco Tulio Valente: [Engenharia de Software Moderna](https://engsoftmoderna.info/) (chapters 2–8) and [Fundamentos de Manutenção de Software](https://manutencaosoftware.org/) (chapters 2–5, 8, and 10). Both are licensed for personal use only, without redistribution or modification, so no text is copied here.

## Ideas from other skills

The three checks beyond the diff in `file-pr` are original text based on ideas from `pr-audit` in [akitaonrails/my-skills](https://github.com/akitaonrails/my-skills). Because that repository states no license, no text is copied here.

`research-depth` is original text based on the one-idea focus and parked tangents of `research-depth` in [vtrivedy/skills](https://github.com/vtrivedy/skills). That repository states no license either, so no text is copied here.

## MIT License

The following text applies to each MIT-licensed entry above with its corresponding copyright line.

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
