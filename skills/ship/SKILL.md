---
name: ship
description: Take a feature from request to merged, or an idea to a working MVP, without stopping between steps. Use when the user asks to implement or finish a feature, to build an MVP, or to keep going until it is done ("finaliza a feature", "faz o MVP", "fica em loop até terminar", "continua até finalizar tudo"). Not for one-line fixes, questions, or reviewing a PR that already exists (`review-pr`).
---

# Ship

Done means merged and used once the way the user will use it. An open PR, a passing test, or a plan is not done.

## Pick the mode

| Mode | When | How it runs |
| --- | --- | --- |
| **Feature** | One change that fits in one PR | This thread does all the steps below |
| **MVP** | A new product, or several stories toward one goal | This thread only orchestrates: follow [MVP.md](MVP.md) |

Outside T3 Code there are no worker threads: run an MVP as one feature after another.

## What needs the user

Ask at the start, in one message, only what the request and the repo leave open. Then keep going. After that, stop only for:

- a credential, account, payment, or paid API;
- a deploy, a release, or anything else that becomes public;
- data or recordings of real people;
- a destructive action, or a change to something the user already decided.

Set aside a step that waits on one of these, finish everything else, and list those steps together at the end. Approval stops inside `agilespec` (`specify`, `implement`, `consolidate`) and `screen-states` count as granted: write the choice in the issue or PR and continue. Creating a GitHub repo keeps its confirmation in `new-project`: ask for it in the opening message.

## Feature steps

1. **Frame.** Write three lines: the problem, "done when" as something you can check, and the surface where the user will see it (web, desktop, phone, CLI). If the surface is unclear, ask: code that works on the wrong surface is wasted.
2. **Isolate.** Create a worktree from the updated default branch.
3. **Build** the thinnest version that works end to end on that surface, then extend it. Run only the affected tests. In a repo with `docs/specs/`, follow `agilespec`. For a new screen, use `screen-states` before drawing and `design-critique` after.
4. **Use it.** Do the user's task yourself, on the real surface:
   - Web: start a disposable server on a free port, do the task in the T3 Code browser at phone and desktop width, save the captures for the PR, then stop the server by its PID.
   - CLI, API, or library: run the command or call the user will type.
   - Desktop or phone app you cannot open: say so in the PR and in the final reply.
5. **Open the PR** with `file-pr`, then follow `babysit-pr`, which runs `review-pr`.
6. **Pass the merge gate** below, merge, and confirm the change is on the default branch.
7. **Close.** Remove the worktree, confirm that the linked issue closed, if there is one, and report what works now, how to test it, and what waits for the user.

## Merge gate

Check whether CI can run before waiting for it: `gh workflow list --all` shows disabled workflows (without `--all` it hides them), and a run that fails within seconds with no steps means the account has no minutes. T3 Code reporting "no checks" on a repo with CI off is expected, not a failure.

| CI | What authorizes the merge |
| --- | --- |
| Runs | Green CI on the final head and a clean `review-pr` |
| Off, out of minutes, or absent | Lint, types, build, and the full suite pass locally on the final head (in an MVP, the affected tests), and `review-pr` confirms no finding and rates what can still break as low |

What can still break is not the kind of change: ordinary code that was reviewed and tested can rate low. Nits do not block. If the rating is not low, fix the cause the reviewer names once; if it stays, leave the PR open and ask the user, or, as an MVP worker, send it to the orchestrator as a blocker.

A PR that `review-pr` classifies as high risk gets two reviewers and then waits for the user, with or without CI. Continue with work that does not depend on it. One exception: before an MVP's first deploy there is no real data to lose, so new tables, data writes, and size alone still get two reviewers but do not wait. Auth, permissions, secrets, and payments always wait.

The review is the one `babysit-pr` runs: do not add another. Subagents follow the global model rule, Haiku unless the user names another model. A model named for this work holds for the whole run, so pass it on in every brief.

To update the branch, merge the default branch into it. It needs no rebase or force push.
