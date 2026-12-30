---
name: recall
description: Rebuild where a project stands from memory, git, and GitHub, with every claim checked against the live state. Use when the user returns to a project or asks "onde paramos", "o que falta", "o que temos pendente", or "o que temos para fazer aqui". Not for checking on work running in this session, which gets the short status reply.
---

# Recall

Memory says what was true when it was written. Git and GitHub say what is true now. Read both, and let the live state win.

This is read-only. Do not start the next task until the user asks.

## 1. Set the scope

Use the current project and the topic the user named. If they named none, cover the open work. Say the scope in one line when it is narrower than the question.

## 2. Read both records

Run these in parallel:

- **Memory** (these tool names are from ai-memory; use what your memory tool has, or the notes in the repo when you have none): the full page that records the project's state first (usually under `notes/`, such as `current-state.md` or `project-status.md`; find it with `memory_recent` or `memory_query`), then the decision pages it names. Of the open handoffs, read only the newest one that a person or agent wrote; the ones that only say "Session ended" add nothing. List handoffs without accepting them, even though `ai-memory-handoff` accepts one for the same question: accepting consumes it, so accept only when the user starts the next task. Skip raw session transcripts unless a decision is missing from the pages.
- **Work in progress:** `git worktree list`, `git status --short` in each worktree, and branches ahead of the default branch.
- **GitHub:** open PRs with their checks and review state, open issues, and PRs merged since the last memory entry.
- **Plan:** the file the project's README or `AGENTS.md` names (`PLAN.md`, `docs/specs/`).
- **Failed attempts:** reverts in `git log` on the topic, so the next attempt does not repeat one.

If a source is unavailable, say which one.

## 3. Compare

Check every PR, branch, issue, and "next step" that memory mentions against the live state. A step memory calls pending may already be merged. When they disagree, report the live state and name the page that is out of date.

Uncommitted work and branches with no PR are the easiest to lose, so always list them.

## 4. Reply

1. One sentence: what this project is trying to finish, and how far it is.
2. At most 5 threads, the ones waiting on the user first, each with one tag, in the language of the chat: `[merged #N]`, `[open PR #N]`, `[in progress <branch>]`, `[uncommitted]`, `[reverted #N]`, `[blocked: <reason>]`, or `[not started]`. Say in one line how many were left out.
3. What was tried and did not hold, if anything.
4. The one next step you recommend, and why it comes first.

Describe each PR and issue by what it does, not only by its number.
