---
name: readme-docs
description: Write a short README with docs/ topics. Use when the user asks to write, rewrite, or update a README or docs.
allowed-tools: Bash, Read, Edit, Write
---

# README and docs layout

A README is the entry point, not the manual. Someone landing on it must learn what the repo is,
install it, and run it within one screen; everything else is one link away in `docs/`.

## When to split

A README of 75 lines or fewer stays whole, with no `docs/`. Above 75 lines, apply the skeleton
below and move the rest into `docs/`. A repo that already has `docs/` keeps using it at any size.

## README skeleton

Sections in this order. Drop a section that has nothing real to say; never pad one.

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

- The title is the repo's name, matching the package name; if they differ, give the package
  name in parentheses.
- Optional sections, between Quick start and Documentation, only when the repo has them: one
  integration snippet (e.g. `## GitHub Action`), and for research or analysis repos
  `## Reproducing the numbers`, a table of number → script → output (→ LaTeX label when a text
  consumes it). `## Attribution and licenses` goes last when third-party code or data needs
  crediting.
- The README is for people. Rules for coding agents live in `AGENTS.md` / `CLAUDE.md`; neither
  file repeats the other, and the README links to `AGENTS.md` only from Development, if at all.

## docs/ files

`docs/specs/` belongs to the `agilespec` skill. None of the rules in this skill apply to it.

- One topic per file, lowercase kebab-case names (`install.md`, `full-run.md`, `data-layout.md`).
  `ARCHITECTURE.md` is the one uppercase exception.
- Each file starts with a single `# Title`, then one sentence saying when to read it. Subsections
  are `##`.
- Each file is one Diátaxis type, and its name says which:
  - **Tutorial**: a first run, start to finish, every step known to work.
  - **How-to**: numbered steps for one task (`full-run.md`, `install.md`).
  - **Reference**: tables and facts shaped like the thing described (`stages.md`, `rules.md`),
    no instructions inside.
  - **Explanation**: why the design is what it is (`ARCHITECTURE.md`).
  A how-to that needs a reference table links to it instead of holding it.
- Link between docs with relative links (`[data-layout.md](data-layout.md)`), never "see below"
  across files.

## Keeping docs current

- A change that alters a documented command, flag, path, or output updates the doc in the same
  commit.
- A new file in `docs/` gets its row in the README's Documentation table in the same commit; a
  deleted one loses it.

## Restructuring an existing README

1. Read the whole README and any `docs/`. Map each section to a target file and Diátaxis type;
   present the map only if a section has no obvious home or would mix two types.
2. Move text verbatim: slice it by line range with a script, do not retype it. Only headings
   change level, and "below"/"above" references that now cross files become links.
3. Grep the repo for the README's section names and the word `README` (code comments, scripts,
   configs) and repoint each reference to the new doc.
4. Run both checks below; fix what they print.
5. Report the section → file map and the checks' output.

## Checks

From the repo root, after editing and before committing. `REV` is the commit holding the old text.

Lost text: prints each word that appears fewer times than before. Rewrapping and moving print
nothing; expect only the words of references you rewrote.

```bash
REV=HEAD
words() { grep -v '^#' | tr -s '[:space:]' '\n' | grep -v '^$' | sort | uniq -c; }
{ git show "$REV:README.md"; git ls-tree -r --name-only "$REV" docs |
  while read -r p; do git show "$REV:$p"; done; } | words > /tmp/old.cnt
cat README.md docs/*.md 2>/dev/null | words > /tmp/new.cnt
awk 'NR==FNR{o[$NF]=$(NF-1);next}{n[$NF]=$(NF-1)}END{for(w in o) if(n[w]<o[w]) print o[w]-n[w], w}' \
  /tmp/old.cnt /tmp/new.cnt
```

Broken links: prints each relative link whose target does not exist.

```bash
for f in README.md docs/*.md; do
  [ -f "$f" ] || continue
  awk '/^```/{fence=!fence; next} !fence' "$f" | grep -oE '\]\([^)]+\)' |
  sed -E 's/^\]\(<?([^)#[:space:]>]*).*/\1/' | grep -vE '^(https?:|mailto:|$)' |
  while read -r l; do [ -e "$(dirname "$f")/$l" ] || echo "broken: $f -> $l"; done
done
```

## Rules

- Language follows the repo: an English repo gets English docs; a file already in another
  language keeps it.
- Wrap prose at the repo's line length (ruff `line-length`, `.editorconfig`, or the existing
  README's width).
- Every command in the README must run as written from the repo root, with placeholders in
  `<ANGLE_BRACKETS>`.
- No badges, emojis, tables of contents, or marketing language. Facts and commands only.
- Do not invent content to fill a section; a missing install step is a question for the user.
