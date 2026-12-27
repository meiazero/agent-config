---
name: review-pr
description: Review a pull request or a finished feature branch before merge, with a fresh reviewer and verified findings. Use when the user asks to review, analyze, or check a PR (theirs or someone else's), when a long feature run finishes, or before merging a PR on the user's behalf.
---

# Review PR

Keep three jobs apart: a fresh reviewer finds the problems, the author fixes them, and the merge gate decides. An author reviewing its own diff misses the same things it missed while writing it.

## Scope

1. If the repo has a `REVIEW.md` on its default branch, read it first. Where it conflicts with this skill, the repo's file wins.
2. Find the goal: the linked issue and its "done when", or, for a long feature run, the user's original request. Review the diff against that goal, not only for bugs. Unit tests can all pass while the feature is broken.
3. Rate the risk from what the diff touches:
   - **Low:** docs, copy, comments, or tests only. Passing automated checks are enough; skip the reviewer and report no findings and a low rating. Instructions and skills that agents follow are never low risk.
   - **Medium:** ordinary code. One reviewer.
   - **High:** auth, permissions, secrets, data writes or migrations, deploy, CI, payments, or more than 1,000 changed lines. Two reviewers, blind to each other.

## Review

Run each reviewer as a subagent that did not write the code, picking the model by the global Subagents rules. Pass it the goal, the diff (`gh pr diff <n>`; for a local branch, `git diff $(git merge-base <base> HEAD)` plus any untracked files from `git status --short`, so uncommitted work is included), and the list below. Never pass the author's summary or your own conclusion.

Report:

- **Failures only:** wrong behavior, crash, data loss, security hole, broken contract, or the goal not met. For each, give the input or state that triggers it and the wrong result.
- **Evidence:** `file:line` for every finding.
- **Pattern:** when a bug comes from a mistake that can repeat, search the repo for other sites and list them.
- **Regression areas:** callers or flows the change can break that no test covers.
- **What can still break** once the findings are fixed: low, medium, or high, with the reason. The merge gate uses this rating when CI is off.
- **Nits** (naming, style, simplification): at most five, marked as nits. Without the cap, review rounds never end.

Skip generated files, lockfiles, vendored code, and whatever CI already checks (format, lint, types).

## Verify

Have a second subagent check every finding against the code, and drop the ones that do not hold. One round is enough: run another review only when a fix introduced a blocking bug.

## Act

- **Only a review was asked** ("revisa", "analisa"): report to the user and change nothing.
- **Fixing was asked, or the review is part of your own work on the PR:** fix confirmed findings in a follow-up commit through `commit`. Leave the rest as review comments through `leaving-pr-comments`, each with the reason it was not fixed.
- **Someone else's PR:** report to the user. Post comments through `leaving-pr-comments` only when the user asks.

Report to the user: the verdict (merge, fix first, or block), confirmed findings ranked most severe first, and what nobody checked (untested paths, no browser check, CI off or skipped).
