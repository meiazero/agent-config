---
name: agents-md-audit
description: Audit agent instruction files and flag lines to cut, fix, or add, reporting before changing anything. Use when the user asks to audit, review, prune, or trim AGENTS.md, CLAUDE.md, GEMINI.md, or other agent instructions.
argument-hint: "[file, or all instruction files in the repo]"
---

# Agent Instructions Audit

An instruction file earns a line only when a fresh agent would make a concrete mistake without it. Every extra line steals attention on every task, and bloated files get ignored. Report first, change nothing, and apply only approved actions.

## 1. Find the files

Check `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, `.cursor/rules/`, and nested copies in subfolders. Note which agent loads each file and from where. Audit global files only when asked.

## 2. Flag each line

| Flag | Meaning | How to check |
| --- | --- | --- |
| Default | The model already does this (e.g., "write clean code") | Ask if a fresh agent would get it wrong without the line |
| Enforced | A linter, formatter, hook, or CI already enforces it | Locate the enforcing config; keep only the command to run the check locally |
| Enforceable | Prose rule that should become code, types, a lint rule, test, or CI check instead | Propose the deterministic check first, then delete the prose |
| Discoverable | Quickly visible from the repo (folder layout, `package.json` scripts) | Keep if slow or error-prone to find; always keep pointers to decision registries like `docs/specs/project/decisions.md` |
| Stale | Path, command, or name that no longer exists | Check with `ls`, `grep`, or `--help` |
| Conflict | Contradicts another line or file | Quote both lines |
| Vague | Unverifiable (e.g., "be careful with auth") | Rewrite as a concrete rule or cut |
| Misplaced | Long reference needed only for specific tasks | Move to a doc or skill and leave a one-line pointer |

## 3. Find what is missing

Propose a new line only when evidence shows its absence caused a mistake:

- a revert or fix commit in `git log`;
- a correction the user repeated;
- a decision registry (such as `docs/specs/project/decisions.md`) with no pointer in any instruction file;
- domain knowledge not inferable from the code.

## 4. Report

| # | File:line | Flag | Evidence | Action |
| --- | --- | --- | --- | --- |

- `Action` is `Delete`, `Rewrite`, `Move`, or `Add`. Omit unchanged lines and end with `Kept: <n> lines`.
- Report each file's line count and UTF-8 byte size (note targets: Anthropic `<200` lines per `CLAUDE.md`, Codex `32 KiB` default `project_doc_max_bytes`).
- Rank rows by attention saved.

When two files duplicate content, propose one canonical file and have the others symlink or import it using the agent's native syntax (e.g., `@AGENTS.md`; plain Markdown links are not loaded). Verify that every consuming agent follows that symlink or import first; if unverified, keep the essential rule in each file. Wait for approval, then apply only approved rows.
