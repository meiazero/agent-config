---
name: readme-docs
description: Write a short README with docs/ topics. Use when the user asks to write, rewrite, or update a README or docs.
allowed-tools: Bash, Read, Edit, Write
---

# README and docs layout

A README is an entry point, not a manual. Readers should understand what the repo does, install it, and run it within one screen; everything deeper lives one link away in `docs/`.

## When to split

Keep READMEs of 75 lines or fewer self-contained without `docs/`. Above 75 lines, apply the skeleton below and move details into `docs/`. Repos that already have `docs/` keep using it at any size.

## README skeleton

Follow this section order. Drop empty sections.

```markdown
# <repo-name>

<One paragraph: what it is and what it does, two to three sentences.>

- <Highlight: a fact about scope, layout, or capability, with numbers when there are any.>
- <Highlight.>
- <Status or limit the reader must know first, such as "no results yet".>

License: [<SPDX>](LICENSE).

## Install

<The exact commands, in one fenced block. One line on where they run if it matters.>

## Quick start

<The commands a first run needs, one fenced block, a trailing `# comment` per line only where
the command does not say it. One closing line linking the doc with the details.>

## Documentation

| Document | Covers |
|---|---|
| [docs/<topic>.md](docs/<topic>.md) | <What the reader finds there, as a comma-separated list> |

## Development

<Test, lint, and hook commands in one fenced block, then at most three bullets for
non-obvious rules (toolchain, release process).>
```

- Optional sections between Quick start and Documentation (only when applicable): one integration snippet (e.g. `## GitHub Action`), and for research/analysis repos `## Reproducing the numbers` (a table mapping number → script → output → optional LaTeX label). Put `## Attribution and licenses` last when crediting third-party code or data.
- README is for humans. Agent rules live in `AGENTS.md` / `CLAUDE.md`; never duplicate content between them, and link to `AGENTS.md` only from Development if needed.

## docs/ files

`docs/specs/` belongs to `agilespec`; none of the rules here apply to it.

- One topic per file. After the title, one sentence states when to read it.
- Match each file to one Diátaxis type reflected in its name:
  - **Tutorial**: end-to-end first run with every step verified.
  - **How-to**: numbered steps for a single task (`full-run.md`, `install.md`).
  - **Reference**: tables and facts mirroring the subject (`stages.md`, `rules.md`), with no procedural steps.
  - **Explanation**: design rationale (`ARCHITECTURE.md`).
  Link to a reference table from a how-to rather than embedding it.

## Keeping docs current

Update docs in the same commit whenever a command, flag, path, or output changes.

## Restructuring an existing README

1. Read the entire README and any `docs/`. Map each section to a target file and Diátaxis type; present the map only if a section lacks an obvious home or mixes types.
2. Move text verbatim by line range with a script. Do not retype. Adjust heading levels and convert cross-file "below"/"above" references into links.
3. Grep the repo for old README section names and `README` (comments, scripts, configs) and repoint every reference.
4. Run the check below with `--rev` and fix any issue reported.
5. Report the section → file map and check output.

## Checks

Run `scripts/check-readme <repo>` before committing. It checks length, title, `docs/` names and headings, the Documentation table, relative links, and banned content. After moving text, add `--rev <commit holding the old text>`: it lists each word that appears fewer times than before, and only the words of references you rewrote should show up.

## Rules

- Wrap prose to the repo's line length (ruff `line-length`, `.editorconfig`, or existing README width).
- Every README command must run verbatim from the repo root, using `<ANGLE_BRACKETS>` for placeholders.
- No marketing copy; facts and commands only.
- Never invent content to pad a section; ask the user if an install step is missing.
