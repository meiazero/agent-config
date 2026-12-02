---
name: babysit-pr
description: Watch a pull request through CI and review, fixing real findings. Use right after opening a PR, or when the user asks to monitor, watch, or babysit one.
---

# Babysit PR

Take a PR from open to ready (or merged, when the user asked for a merge)
without writing a polling loop and without growing the PR.

## Waiting

Never write your own watcher, polling loop, or `sleep` loop. Use one watcher
per PR: `watch_pull_request` in T3 Code, `pr-wait` everywhere else. Never run
both on the same PR. Every watcher on a GitHub account shares one rate limit.

A PR you just opened, or a request to babysit or monitor one, is permission to
run the watcher. It ends on its own.

### In T3 Code: `watch_pull_request`

Handle the existing checks and comments first. Then call `watch_pull_request`
and end your turn. T3 Code wakes you when a check fails, the required checks
pass, someone comments or reviews, or the branch conflicts.

- **Only the thread that owns the PR watches it.** A delegated child task never
  calls `watch_pull_request`. It returns the PR URL, head SHA, and pending
  check and review state to its parent, which then babysits the PR.
- **A wake is news, not a merge decision.** Check the merge gate yourself.
- **Unwatch when you hand off.** When you stop (ready, blocked, or asking the
  user a question), call `unwatch_pull_request` first. A merge or close ends
  the watch on its own.
- **"Stopped watching, could not read it"** usually means the GitHub rate limit
  is used up. Run `gh api rate_limit --jq .resources.graphql`. If `remaining`
  is near 0, wait for `reset` with one background command, then watch again.
  Never re-watch in a tight loop.

### Everywhere else: `pr-wait`

Run `scripts/pr-wait` from this skill's directory by its absolute path.

```bash
pr-wait <pr> [--repo owner/name] [--until ready|green|any-change]
```

It prints one line per real event. Exit 0: the `--until` condition is met or
the PR merged. Exit 1: it needs you (a required check failed, conflicts,
unresolved threads, BEHIND, PR closed). Exit 2: bad input or another watcher
already owns the PR.

- `ready` (default): required checks green, no unresolved threads, not BEHIND.
  If Greptile or Macroscope has appeared on the PR, it also waits for their
  review of the head. Use this to babysit.
- `green`: required checks only.
- `any-change`: exit on the first event.

A PR with no checks at all never turns green, so `green` and `ready` never exit
0. Run `gh pr checks <pr>` first. On "no checks reported" with no
`.github/workflows/` in the repo, tell the user the repo has no CI instead of
waiting. With workflows present, the checks are still registering: watch anyway.

In Claude Code, run it with the Monitor tool (`timeout_ms: 3600000`) so each
line wakes you. Without a monitor, run it as one long command.

Start it again after you push, after you handle an exit 1, and after a resume.
It keeps state in `~/.local/state/pr-wait/`, so nothing that arrived in between
is lost. If it says another pid already watches the PR, do not start a second
one. Kill the old one only if its events do not reach you.

With either watcher: when an event needs no action, end your turn without a
message. Never post or say "still waiting".

## GitHub rate limits

`gh pr create`, `gh pr view`, and `gh pr checks` use GraphQL. When GraphQL is
used up, the REST limit is separate and usually still has room. Read the PR
with `gh api repos/<owner>/<repo>/pulls/<n>` and checks with
`gh api repos/<owner>/<repo>/commits/<sha>/check-runs`.

## Reviews and CI

Only act on checks and comments newer than the latest push. Verify every
finding, human or bot, against the source before changing code. Fix real
findings and CI failures. Tell repository failures apart from infrastructure
flakes: rerun a flake once with `gh run rerun <id> --failed`, and fix a
repository failure.

Every push in this loop goes through the pre-push rule: a subagent reviews the
diff for implementation bugs, you fix what it confirms, then push. Include the
checks beyond the diff from step 4 of the `file-pr` skill.

Post every comment with the `leaving-pr-comments` skill. A finding you decline
gets a reply with the reason, then the thread is resolved. A real finding you
will not fix now gets a review comment saying so. Never open an issue for it
unless the user asks.

Keep the PR at the size the user's goal needs. Review loops grow a PR one
cheap-looking fix at a time. Fix real bugs in the intended case. Decline the
rest with a written reason: unneeded tests, guards for edge cases that do not
matter, extra compatibility, and small performance costs. Prefer the fix that
deletes or narrows code.

## Base branch and merging

`pr-wait` reports when new base commits touch this PR's files and when the PR
becomes BEHIND or DIRTY. `watch_pull_request` reports conflicts only, so check
for BEHIND yourself before you call the PR ready. Rebase when needed.

If an overlapping PR makes this one obsolete, stop watching, tell the user, and
ask before closing the PR.

Stop when `pr-wait --until ready` exits 0, or in T3 Code when the merge gate
passes on the latest head. Merge only when the user asked for it; otherwise
report that the PR is ready. Right before a merge, run `git fetch` and check
the PR again. Never merge when CI is not green, the PR is BEHIND or DIRTY, or
base commits that landed after the last green run touch this PR's files: rebase,
push, and wait for green again. Merge with `gh pr merge --merge`, then delete
the branch's worktree.
