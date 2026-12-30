# MVP

This thread is the orchestrator. It frames, launches, merges, and reports. Workers write the code and get it reviewed, one T3 thread and one worktree per issue. Asking for an MVP is the user's request for the issues, the threads, and the scheduled task below.

## 1. Frame

1. **Settle four things** before any code: who uses it first, on which surface (web, desktop, phone, CLI), the one journey that proves the MVP, and what stays out. Ask only about the open ones, in one message, each with your recommendation. If the repo lacks CI, ask in the same message for approval to merge the foundation PR: it adds a workflow, and such a PR waits for the user otherwise.
2. **Work inside the project.** Pull request tools fail in a thread whose project is not the repo. In a scratch thread, or when the repo does not exist yet: create the repo with `new-project`, or let `t3_project_create` make it when no template fits, then create the size labels as in `repo-setup`; register it as a T3 project; launch the orchestrator thread there with the four answers; give the user its link; and stop.
3. **Write the finish condition,** in the language of the chat: "The MVP is ready when <persona> can <journey> on <surface>, the full suite passes, and every story is merged, except the ones that wait for the user or depend on one that does."
4. **Create three simulated stakeholders** in `docs/stakeholders.md`: people who would really use, pay for, or be affected by the product, each with a goal and a worry. When a product question comes up, ask all three as separate subagents and decide. They cannot change what the user decided or approve anything under "What needs the user".
5. **Write the backlog as GitHub issues,** one user-visible story each, small enough for one PR in feature mode, all in a GitHub milestone named `MVP`. Issues outside the milestone are not part of this work: never launch them or wait for them. The issue is the spec, so write it for a worker that knows nothing else:

   ```markdown
   ## What it solves
   <who can do what after this, in two lines>
   ## Done when
   <one checkable line per result, with real values, and the edge cases that matter>
   ## Careful with
   <data, security, compatibility, how to undo it; or "nothing special">
   ## Out of scope
   <what the next stories own>

   Blocked by: <#n, #m | none>
   ```

   Create the blockers first, so the numbers are real. When the repo has `size:` labels, give each issue one. The first issue is the foundation, one PR with only what the repo lacks: `agilespec` `setup`, then `repo-setup` with the repo's profile. Projects made by `new-project` already have lint, the hook, and CI, so `repo-setup` adds the rest. For a public repo, ask for the license and the security contact in the opening message. The first story comes next: the thinnest version of the whole journey on the real surface, so the user can open something after the first merge. Deploy is the last story and belongs to the user.
6. **Order them.** Two stories that change the same schema, migration, or shared file never run at the same time. Put auth and other high-risk stories where few others depend on them, because their PRs wait for the user.

## 2. Launch

Run the foundation alone, then the first story alone. After they merge, keep up to three workers running; read `t3_environment_read` first and launch fewer when the machine is loaded.

Use `t3_thread_launch` with the title `#<issue> <short name>`, `notifyOnCompletion: true`, and a worktree from `origin/<default>` with `startFromOrigin: true`. Never stack a PR on another one. Link each issue to its worker with `link_issue`.

Brief each worker with:

```text
Implement issue #<n> of <owner/repo> up to a PR ready to merge. Use the `ship` skill in feature mode,
steps 1 to 6, including the review that `babysit-pr` runs and the skills that its table names for this change.
Run `agilespec` `specify` and `implement`, but not `consolidate`. The orchestrator (thread <id>) merges.

Read first: gh issue view <n>, <the repo files that matter>.
Already decided: <decisions that affect this story>.
Out of scope: <what the other running stories own, by file or feature>.
Checks: affected tests while editing; lint, types, build, and affected tests once on the final head, with the command, result, date, and git tree written in the PR.
CI: <runs | off, do not wait for it>.
Subagent model: <the one the user or their global instructions name | default>.
Do not merge, deploy, or open threads. Do not stop for approval.
When the PR is ready, or something blocks you for good, send one message to the orchestrator with
t3_thread_send: PR URL, head SHA, the review verdict and risk rating, what you did not verify, and what other stories must know.
```

The orchestrator is this thread: `t3_thread_list` gives its id. The worker has to send that message because `notifyOnCompletion` fires only for its first run.

## 3. Keep it moving

**Heartbeat.** Right after launching the first worker, create one scheduled task with `schedule_task`, bound to this thread, every 60 minutes: "ship heartbeat: resume stopped workers, merge what is ready, launch what is unblocked, and finish the MVP when only the user can move it. If nothing changed, end silently." A usage limit stops every thread at once, this one included, and nothing else restarts them. A run that hits the limit does nothing, and the next one resumes the work. Delete the task when the MVP ends.

On each wake, whatever its cause, rebuild the state from GitHub and not from memory, because this conversation may have been summarized: the open issues of the milestone, with their `Blocked by:` lines and labels, and the open PRs. Find each worker with `t3_thread_list` by the issue number in its title. Then:

1. **Resume stopped workers.** For a failed or idle worker without a ready PR, whose issue does not have the `needs-user` label, read its last messages. After a usage limit or a server restart, send it "continue from where you stopped" plus the state of its branch. After the same failure twice, limits and restarts aside, split the story or relaunch it in a new thread with what was learned, on the same branch; stop and settle the old thread first, so two never work on one story. If the new thread fails the same way, label the issue `needs-user`.
2. **Merge what is ready,** one PR at a time, through the merge gate in [SKILL.md](SKILL.md#merge-gate). Confirm that the worker's review covers the final diff instead of reviewing again; if the diff changed since, send the worker back to `babysit-pr`. List the high-risk ones that wait for the user in every reply, and launch stories that do not depend on them. Put the label `needs-user` on the issue of anything that waits for the user, a PR stopped by the merge gate included, with the comment that [SKILL.md](SKILL.md#what-needs-the-user) describes. Leave its worker alone until the user answers.
3. **Tell running workers** about a merge that touches their files, so they merge the default branch now.
4. **Settle the merged worker** with `t3_thread_organize`, and remove its worktree.
5. **Launch the next unblocked story:** every issue in its `Blocked by:` line is closed, and it has no `needs-user` label, no open PR, and no worker thread. If a blocker was closed without being done, rewrite the story first.
6. **Check the end.** When no worker is running and every open issue of the milestone waits for the user or for one that does, the heartbeat has nothing left to do. If the finish condition holds, go to [Finish](#5-finish) in this same wake, even if nothing else changed. If it does not, because the journey itself waits for the user, delete the heartbeat and report the MVP as paused, with what the user has to answer.

Then end the turn. Never sit in a polling loop. If no worker is running and nothing can be launched for any other reason, tell the user what is stuck instead of ending silently.

## 4. Check each wave

A wave ends when the running stories have merged. Then, once:

1. Run the full suite on the updated default branch and fix what broke.
2. Have one subagent, playing the first user, do the journey on the real surface with no hints. File what blocked or confused it as issues: in the `MVP` milestone when it breaks the journey, outside it otherwise.
3. Run `agilespec` `consolidate` for the merged stories, and update the README and docs, in one PR. Do not do this per story: parallel stories would edit the same files.
4. Show the user a capture of what works now and the command to open it.
5. Sort the open issues into "can be done now" and "needs the user". Launch the first group without asking.

## 5. Finish

The MVP ends when the finish condition holds and every open issue of the milestone has the `needs-user` label or is blocked by one that does. Then:

1. Delete the heartbeat, unwatch PRs, settle the workers whose stories merged, and remove their worktrees. Keep the worker, branch, and worktree of every story that waits.
2. Save the project status to the project memory, if you have a memory tool (such as ai-memory), or else in a comment on the milestone's last issue: what works, what was decided and why, and what waits for whom.
3. Report the finish condition as met or not, how to open the app, what no one tested on a real device or with real data, and the steps that wait for the user, deploy first.

Leave this thread open. Settle it when the user accepts the result.

## When the user answers

At any time, for each story the answer settles, and only for those:

1. Before anything else, write the answer in a comment on its issue, a merge approval included, and remove the `needs-user` label. A summary can erase the conversation, not the issue.
2. If the user approved a merge, merge that PR as in step 2 of the loop; the approval replaces the risk rating, not the checks. If the result of lint, types, build, or tests on the tree of that head is missing, run them, or ask its worker and move on: its reply wakes you, and you merge then. Otherwise send the answer to the story's worker with `t3_thread_send`, or launch one if it has none.
3. Go through the loop now, in this same turn: a merge may have freed a story, and that story launches now. Create the heartbeat again if it was deleted and work is left.

When the user asks how it is going, answer with stories, in the language of the chat: "6 of 9 stories merged, about 2 h left; #14 (invite by link) is the slowest."
