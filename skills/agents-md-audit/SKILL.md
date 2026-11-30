---
name: agents-md-audit
description: Audit agent instruction files and flag lines to cut, fix, or add, reporting before changing anything. Use when the user asks to audit, review, prune, or trim AGENTS.md, CLAUDE.md, GEMINI.md, or other agent instructions.
argument-hint: "[file, or all instruction files in the repo]"
---

# Agent Instructions Audit

An instruction file earns a line only when the model would make a concrete mistake without it. Every other line costs attention on every task, and a long file gets partly ignored. Report first, change nothing, and apply only the approved actions.

## 1. Find the files

Look for `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, `.cursor/rules/`, and nested copies in subfolders. Note which agent loads which file, and from where. Audit global files only when the user names them.

## 2. Flag each line

| Flag | Meaning | How to check |
| --- | --- | --- |
| Default | The model does it anyway, like "write clean code" | Ask whether a fresh agent would get it wrong without the line |
| Enforced | A linter, formatter, hook, or CI already enforces it | Find the config that does. Keep the command that runs the check locally |
| Discoverable | Reading the repo shows it quickly and reliably, like a folder listing or the scripts in `package.json` | Keep it if finding it is slow or easy to get wrong. Always keep pointers to decision registries such as `docs/specs/project/decisions.md` |
| Stale | A path, command, or name that no longer exists | `ls`, `grep`, or the command's `--help` |
| Conflict | Contradicts another line or another file | Quote both lines |
| Vague | Can't be checked, like "be careful with auth" | Rewrite it as a concrete rule, or cut it |
| Misplaced | Long reference that only some tasks need | Move it to a doc or a skill, and leave a one-line pointer |

## 3. Find what is missing

Propose a new line only with evidence that its absence caused a mistake:

- a revert or a fix commit in `git log`;
- a correction the user repeated;
- a decision registry, such as `docs/specs/project/decisions.md`, that no instruction file points to;
- domain knowledge the model can't infer from the code.

## 4. Report

| # | File:line | Flag | Evidence | Action |
| --- | --- | --- | --- | --- |

- `Action` is `Delete`, `Rewrite`, `Move`, or `Add`. Leave unchanged lines out of the table, and end with `Kept: <n> lines`.
- Report the line count of each file.
- Rank the rows by how much attention they save.

When two files repeat the same content, propose one canonical file, with the others as a symlink to it or importing it with the agent's own syntax, such as `@AGENTS.md`. Agents don't load plain Markdown links. Propose it only after checking that each agent that reads those files follows that symlink or import. When you can't verify it, keep the essential rule in each file. Wait for approval, then apply only the approved rows.
