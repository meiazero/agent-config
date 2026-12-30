---
name: correct
description: Turn a mistake the user corrected twice into something the project itself prevents. Use when the user repeats a correction ("já falei isso", "você fez isso de novo", "sempre erra isso"), asks why agents keep making a mistake, or types /correct. Not for auditing a whole instruction file (`agents-md-audit`).
---

# Correct

A rule in prose fails silently when an agent skips it. When a mistake repeats, change the project so the wrong version does not pass.

Never use agent hooks (Claude Code `PreToolUse`, `Stop`, and similar). These projects are edited by Claude, Codex, opencode, and Gemini, and a hook covers only one of them. Use what every agent goes through: the code, the types, the linter, the tests, the git hook, and CI.

## 1. Fix the instance, then confirm it repeats

1. Fix what the user pointed at. If it is already fixed on the default branch, say which commit did it and go on.
2. Look for an earlier case in project memory, `git log` (reverts and `fix` commits), review comments, and the instruction files.
3. Name the class and cite both cases. With only one case, stop here: one mistake does not justify a new check.

If the user only corrected you, offer the prevention in one separate line at the end and wait. Go on when the user asked for it or typed `/correct`.

## 2. Pick the highest level that works

| Level | What to do | Example |
| --- | --- | --- |
| 1. Structure | Leave one supported way. Delete the old path an agent would copy, and replace lists synced by hand with one source. | Two HTTP clients: migrate the callers and delete one |
| 2. Types | Make the wrong state fail to compile. | A branded `UserId` instead of `string` |
| 3. Lint | Add a rule whose message names what to use instead. If the bad pattern is already common, fail only on new cases. | "Import `db` from `@/server/db`, not from `drizzle-orm`" |
| 4. Test | Assert the behavior that broke. It runs in CI. | The export keeps accents in names |
| 5. Script | For a workflow, put the check in the script the skill already runs. | `check-msg`, which checks each commit message |
| 6. Instruction | Only for a judgment call that nothing above can check. | "Prefer three clear lines over a helper" |

Lint and types reach every agent through `.githooks/pre-push`, which runs only lint, format, and typecheck. Tests go to CI.

Before choosing a level, confirm that its check runs in this repo: `git config core.hooksPath` for the hook, and `gh workflow list --all` plus the date of the last run for CI. A test in a repo whose CI is disabled prevents nothing, so choose a level that runs without it, or report that gap.

Put the fix where the class lives: the project's repo when it belongs to one project, `agent-config` when it follows the user across projects. `agent-config` is the repo that holds this skill: get its path with `realpath <folder of this file>/../..`. In a repo or organization the user does not administer, propose the change and leave its settings alone.

## 3. Prove it

1. Run the new check against the real past mistake, from git or rebuilt by hand, and confirm it fails.
2. Run it against the current code and confirm it passes.
3. Delete the prose rule the check replaces, in the repo and in project memory. Never keep both. If you cannot write to memory, name the page that is out of date.

A rule that stays in prose needs its reason and one example of the mistake.

## Report

For each class: the two cases, the level chosen, why a higher level did not work, and the output that proves the check catches the old mistake.
