---
name: commit
description: Commit with conventional, human-written messages. Use when the user asks to commit, push, or open a PR.
allowed-tools: Bash, Read
---

# Commit

Small conventional commits on the current branch. Optionally push and open a PR.

## Usage

Arguments combine in any order, in English or Portuguese:

- `/commit` — what is staged; with nothing staged, the files changed in this session
- `/commit all` — every change in the working tree, split into logical commits
- `/commit all except <path>` — same, leaving `<path>` out
- `/commit push` (`and push`, `e push`) — commit, then push
- `/commit pr` (`--pr`) — commit, push, open or update a PR assigned to me, ready for review; `draft` (`rascunho`) makes it a draft

## Workflow

1. **Sync check.** `git fetch --quiet`, then `git rev-list --left-right --count HEAD...@{u}`. Behind origin: stop before committing, say how many commits, and ask whether to `git pull --rebase`. No upstream: skip.
2. **Read the change.** `git status --short`, `git diff`, `git diff --staged`. Leave out secrets, local env files, and build artifacts, and say which.
3. **Group and stage.** One logical change per commit: `all` over three concerns is three commits. Stage each with `git add <files>`, never `git add -A` or `git add .`.
4. **Commit.** The git hooks run the checks, so do not run tests, lint, or format by hand first.
5. **Push**, only when asked. `git push`, or `git push -u origin <branch>` with no upstream.

Report each commit as `<hash> <subject>` with the undo: `git reset --soft HEAD~<n>` before a push, `git revert --no-edit <hash>` after (`<first>^..<last>` for several).

## Hooks

- **`mise.toml` in the repo:** run `mise exec -- git commit` and `mise exec -- git push`. The hooks call `pnpm` or `node`, which are not on a non-interactive shell's PATH, so a plain `git commit` exits 127.
- **A hook rewrote files** (formatter, `--fix`) and the commit failed: `git add` the same files and retry once.
- **A hook reports real errors:** stop and report `file:line` and the cause. Do not fix them unasked. Never `--no-verify` unless I ask.

## Branch

Commit on the current branch, `main`/`master` included. Create a branch only when I ask, or for `pr` while on `main`/`master` (see REFERENCE.md).

## Commit format

```
<type>(<scope>)<!>: <short description>
```

**Types:** `feat`, `fix`, `refactor`, `test`, `chore`, `docs`
**Scope:** optional, the module or area (`feat(auth): add token refresh`). `!` marks a breaking change.

Subject only by default. Add a body when the subject cannot carry the why: a breaking change, a non-obvious fix, an architectural change. The body says why, not what, wrapped at 72 columns.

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

Rules 2 and 5 apply to commit messages only. PR titles and bodies follow [REFERENCE.md](REFERENCE.md).

## Commit examples

```
test(auth): add token expiration edge cases
feat(api): add webhook endpoint for events
fix(worker): handle nil payload on retry
refactor(store): extract state operations into module
docs(readme): add setup instructions for local dev
chore(ci): add type checking to CI pipeline
```

## PR

For `pr`: on `main`/`master`, create the feature branch first ([REFERENCE.md](REFERENCE.md) step 1), then commit and push, then follow the rest of REFERENCE.md for the title, body, and PR style rules.
