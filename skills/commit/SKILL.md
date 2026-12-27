---
name: commit
description: Commit and push with conventional, human-written messages. Use before any git commit or push, whether the user asked or you decided to, including as a subagent.
allowed-tools: Bash, Read
---

# Commit

Small conventional commits in the task's worktree. Optionally push.

## Usage

Arguments combine in any order, in English or Portuguese:

- `/commit`: what is staged; with nothing staged, the files changed in this session
- `/commit all`: every change in the working tree, split into logical commits
- `/commit all except <path>`: same, leaving `<path>` out
- `/commit push` (`and push`, `e push`): commit, then push

## Workflow

1. **Sync check.** Run `git fetch --quiet` and `git rev-list --left-right --count HEAD...@{u}`. If behind origin, stop, report how many commits behind, and ask whether to run `git pull --rebase`. Skip if there is no upstream.
2. **Inspect changes.** Run `git status --short`, `git diff`, and `git diff --staged`. Exclude secrets, local env files, and build artifacts, and list what was excluded.
3. **Group and stage.** One logical change per commit: `all` across three concerns produces three commits. Stage explicitly with `git add <files>`; never use `git add -A` or `git add .`.
4. **Commit.** Let configured git hooks run checks; do not duplicate their checks manually. Without hooks, checks may run after the push. Run the full suite before reporting ready (a hook counts if it runs the full suite). Validate the commit message with `scripts/check-msg` before committing.
5. **Push** (when asked, or when the global risk rule or `ship` calls for it). Run `git push`, or `git push -u origin <branch>` if no upstream is set. After pushing, run the post-push diff review when the global rule calls for it, never blocking the push on it, and push confirmed fixes in a follow-up commit.

Report each commit as `<hash> <subject>` with its undo command: `git reset --soft HEAD~<n>` before pushing, or `git revert --no-edit <hash>` after (`<first>^..<last>` for multiple commits).

## Hooks

- **`mise.toml` present:** run `mise exec -- git commit` and `mise exec -- git push`. Non-interactive shells lack `pnpm`/`node` on `PATH`, so plain `git commit` exits 127.
- **Hook rewrote files** (formatter or `--fix`) and aborted the commit: re-stage the same files with `git add` and retry once.
- **Hook reports errors:** fix the cause, re-stage affected files explicitly, and retry the failed commit or push. If an external blocker prevents the fix, report it. Never use `--no-verify` unless asked.

## Branch

Commit in the task's worktree. Whether the branch goes straight to the default branch or through a PR follows the risk rule in the global instructions.

## Commit format

```
<type>(<scope>)<!>: <short description>
```

**Types:** `feat`, `fix`, `refactor`, `test`, `chore`, `docs`
**Scope:** optional, the module or area (`feat(auth): add token refresh`). `!` marks a breaking change.

Subject only by default. Add a body only when the subject cannot carry the *why* (breaking change, non-obvious fix, architectural shift). Explain why, not what, wrapped at 72 columns.

```bash
git commit -m "refactor(preflight)!: split the checklist into a package

python -m runner.preflight is gone. --preflight-only runs all three
waves from the main entry point, so there is one way to start a run."
```

## Message rules

1. **Imperative, lowercase** after the prefix, subject under 72 characters
2. **No AI mentions:** never reference Claude, AI, agents, copilot, or assistants
3. **No Co-Authored-By** trailers
4. **No emojis**
5. **No em dashes, en dashes, or double dashes as punctuation:** use colons, commas, or periods (CLI flags like `--fix` are fine)
6. **Human voice:** write like a developer wrote it by hand

Rules 2 and 5 apply to commit messages only. PRs follow the `file-pr` skill.

## Commit examples

```
test(auth): add token expiration edge cases
feat(api): add webhook endpoint for events
fix(worker): handle nil payload on retry
refactor(store): extract state operations into module
docs(readme): add setup instructions for local dev
chore(ci): add type checking to CI pipeline
```
