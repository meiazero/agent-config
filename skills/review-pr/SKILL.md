---
name: review-pr
description: Review a pull request or a finished feature branch before merge, with a fresh reviewer and verified findings. Use when the user asks to review, analyze, or check a PR (theirs or someone else's), when a long feature run finishes, or before merging a PR on the user's behalf.
---

# Review PR

Keep three jobs apart: a fresh reviewer finds the problems, the author fixes them, and the merge gate decides. An author reviewing its own diff misses the same things it missed while writing it.

## Scope

1. If the repo has a `REVIEW.md` on its default branch, read it first. Where it conflicts with this skill, the repo's file wins.
2. Find the goal: the linked issue and its "done when", or, for a long feature run, the user's original request. Review the diff against that goal, not only for bugs. Unit tests can all pass while the feature is broken.
3. Rate the starting risk from what the diff touches. It sets how many reviewers run; [Merge risk](#merge-risk) decides later whether merging is safe.
   - **Low:** docs, copy, comments, or tests only. Passing automated checks are enough; skip the reviewer and report no findings and a low merge risk. Instructions and skills that agents follow start at medium.
   - **Medium:** ordinary code. One reviewer.
   - **High:** auth, permissions, secrets, data writes or migrations, deploy, CI, payments, or more than 1,000 changed lines. Two reviewers, blind to each other.

## Review

Run each reviewer as a subagent that did not write the code, picking the model by the Subagents rules in the user's global instructions, or your harness's default when there are none. Pass it the goal, the diff (`gh pr diff <n>`; for a local branch, `git diff $(git merge-base <base> HEAD)` plus any untracked files from `git status --short`, so uncommitted work is included), and the list below. Never pass the author's summary or your own conclusion.

Report:

- **Failures only:** wrong behavior, crash, data loss, security hole, broken contract, or the goal not met. For each, give the input or state that triggers it and the wrong result.
- **Evidence:** `file:line` for every finding.
- **Pattern:** when a bug comes from a mistake that can repeat, search the repo for other sites and list them.
- **Regression areas:** callers or flows the change can break that no test covers.
- **Nits** (naming, style, simplification): at most five, marked as nits. Without the cap, review rounds never end.

Skip generated files, lockfiles, vendored code, and whatever CI already checks (format, lint, types).

## Verify

Have a second subagent check every finding against the code, and drop the ones that do not hold. One round is enough for the whole diff.

A fix is code that no reviewer saw, even when a reviewer suggested it. After committing fixes, have this subagent review just those commits, callers included, in the same pass that rates the risk again, and report which findings are gone and any new failure the fixes cause, with its trigger. Have it start from the cases that no finding was about: what do the fixes do there now that the code did not do before? If it confirms a failure, fix it and check that fix once more. Then stop: if the second check confirms another, the verdict is "fix first" and the user decides, with no third round. A problem that already happened without the fix starts no round.

This subagent also rates the merge risk below. Run it on the latest GPT Sol when it is available (in T3 Code, `delegate_task` with the Codex provider; in Codex, its own subagents), otherwise on the latest Haiku, or, with neither, on the model that the reviewers use. A model the user names replaces all of these.

## Merge risk

A PR can have no bugs and still be risky to merge. After Verify, have the subagent from Verify (start one if there were no findings to check) rate the five categories below on the current head, so the author never rates its own PR. A PR that starts low stays low: report it as low and skip the rating.

| Category | ✅ | 👀 | ⚠️ |
| --- | --- | --- | --- |
| **Alignment** | Matches the description and the goal; assumptions and unrelated changes are written down | Small undocumented assumption or unrelated change | Does something other than what it says |
| **Impact** | Contained, away from sensitive paths | Shared code, or several callers or screens | Auth, permissions (including rules that let an agent merge or skip a review), payments, personal data, secrets, migrations, major dependency bumps, deploy or infrastructure config, or a break for consumers |
| **Verification** | The changed behavior was seen working, edge cases included; or nothing in the diff runs. Agent instructions do run: the proof is an agent that followed them on a real case | Main path proven, some edge cases only documented | Main path unproven, a visible change with no screenshot or recording, or a performance-sensitive change with no measurement |
| **Rollback cost** | A revert undoes it | A revert needs extra manual steps | One-way: deletes or rewrites data, or publishes something others will depend on |
| **Error detection** | A failure shows up through a test, log, or alert; or there is no critical flow | A failure is logged where nobody looks | Nobody would notice the failure, or a swallowed error or fallback hides it |

- **High:** ⚠️ in Impact, Verification, or Rollback cost, or a PR that started high. In an MVP before its first deploy, new tables, data writes, and size count for none of these (see the merge gate in `ship`).
- **Low:** ✅ in all five.
- **Medium:** everything else.

This level, not the starting one, is the risk that the merge rules in `babysit-pr` ask about. A high PR with no open findings gets the verdict "merge only with the user's approval".

Never average the categories: good marks would hide an irreversible change. Give the evidence for every 👀 and ⚠️: `file:line`, or the proof that is missing. A ✅ in Verification also names its proof (the test, command, or capture), or says that nothing runs.

On your own PR, get the missing proof first (run the test, capture the screen), then have the subagent rate again. After any fix, rate again the categories it touched.

## Act

- **Only a review was asked** ("revisa", "analisa"): report to the user and change nothing.
- **Fixing was asked, or the review is part of your own work on the PR:** fix confirmed findings in a follow-up commit. Leave the rest as review comments through `leaving-pr-comments`, each with the reason it was not fixed.
- **Someone else's PR:** report to the user. Post comments through `leaving-pr-comments` only when the user asks.

Report to the user: the verdict (merge, merge only with the user's approval, fix first, or block), the merge risk, confirmed findings ranked most severe first, and what nobody checked (untested paths, no browser check, CI off or skipped).

Write the merge risk as one line with the level and what raised it. When it is high, or only a review was asked, add the categories that are not ✅:

```
**Merge risk: high**

- **Impact ⚠️:** it changes the `users` table, which login reads.
- **Rollback cost ⚠️:** the migration drops `users.legacy_id` (`db/0042.sql:7`), and a revert does not bring the data back.
- **Verification 👀:** the empty list is described in the PR but not tested.
```
