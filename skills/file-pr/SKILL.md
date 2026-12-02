---
name: file-pr
description: Open a concise pull request, with screenshots or a recording when the change is visual. Use when the user asks to file, open, or create a PR.
---

# File PR

## Before filing

1. On the default branch, create a branch first, named after the change type
   (`feat/`, `fix/`, `docs/`...). Independent items get one worktree and one
   PR each.
2. Check whether a PR for this branch already exists:
   `gh pr view --json number,url,isDraft`. If it does, update it with
   `gh pr edit` instead of opening another.
3. Review the diff locally against the base branch (usually `origin/main`) to
   make sure its contents match the goal.
4. Push through the pre-push rule: a subagent reviews the diff for
   implementation bugs, you fix what it confirms, then push.
   Ask it to look beyond the diff too:
   - **Bug fix:** search for other places with the same mistake. Fix the ones
     inside the PR's goal. The rest go in a review comment once the PR is open.
   - **Changed data shape** (API field, payload, schema, file format): list
     every consumer and check that each one handles the new shape.
   - **Regression test:** it must fail on its assertion without the fix. An
     import error or a missing symbol does not count.

## Title

PR titles usually become merge commit subjects, so follow the repository's
title conventions. Look at recently merged PRs and Git history for examples.
Prefer a concise, human-readable title that explains why the change matters:

BAD

> ❌ perf(server): negotiate permessage-deflate on the websocket

GOOD

> ✅ perf(server): cut websocket frame size by 70%+ with gzipping

## Description

Open with a simple explanation of the problem based on the user's original
prompt, then briefly explain the solution. Do not lead with an implementation
inventory:

BAD

> ❌ Removed implicit workspace carry-over from every "new thread" entry point (cmd+n / cmd+shift+o, sidebar v1/v2 buttons, command palette). New threads inherit only the project from context; branch, worktree, and env mode always come from the configured defaults. Deleted buildContextualThreadOptions, startNewThreadInProjectFromContext, and the v1 sidebar's seed-context machinery.

GOOD

> ✅ My "new worktree" default was ignored when starting new threads on existing worktrees. Super unintuitive. Now your preferences always apply.

Then, each on its own line when it applies:

- `Closes #N`, one line per issue the PR resolves.
- `Depends on #N` when another PR must merge first.
- One short line on how you proved the change.

End with `— Written by <model>`: the exact public model name and version the
harness reports. Name subagent models that wrote part of the change. If the
model name is unavailable, name the harness. Never guess.

Write it in English.

## Screenshots and recordings

For a change the user can see (UI, layout, an animation, a flow), attach proof
to the PR. Skip it for changes with nothing to show.

1. **Capture.** In T3 Code, use `preview_snapshot` with `save=true` for a PNG,
   or `preview_recording_start`, the interaction, then `preview_recording_stop`
   for a video. Elsewhere, use the harness's browser or screenshot tool. The
   user runs the dev server: never start one; if it is not running, ask.
2. **Optimize every image to WebP** before upload, with ImageMagick:
   `convert in.png -strip -resize '1600x>' -quality 80 -define webp:method=6 out.webp`.
   This drops metadata and shrinks only images wider than 1600 px. Open the
   result and check that the smallest text still reads; if not, rerun with
   `-quality 90`. Leave GIFs as they are.
3. **Compress every video to VP9 WebM** before upload, with ffmpeg:
   `ffmpeg -i in.webm -vf "scale='min(1280,iw)':-2" -c:v libvpx-vp9 -crf 36 -b:v 0 -row-mt 1 -an out.webm`.
   This caps the width at 1280 px and drops audio. Grab a frame
   (`ffmpeg -ss <sec> -i out.webm -frames:v 1 frame.png`) and check the text
   reads. Over 10 MB, rerun with `-crf 42`, then add `-r 15`, then trim the
   clip to the part that shows the change.
4. **Reference it in the body** where it belongs, with a local path:
   `![Login error state](./shots/login-error.webp)`. A video needs its own
   paragraph, `![](./shots/flow.webm)`, to render as a player.

Keep capture files out of the commit.

## Filing

Before submission, check the title, description, quotes, and every attachment
(screenshots and recordings included) for secrets and private details. Anyone
with access to the repo can open an uploaded file.

Open the PR ready for review, never as a draft, unless the user said "draft".
In T3 Code, `pull_request_create` takes no assignee: right after it, run
`gh pr edit <n> --add-assignee @me`.

Pass each media file with `--attach` (gh 2.99.0 or later, repeatable, up to 50
per command). gh uploads it and rewrites the matching reference to the hosted
URL; unreferenced files are appended at the end.

```bash
gh pr create --assignee @me --title "<title>" --body-file body.md \
  --attach './shots/login-error.webp#Login error state' \
  --attach './shots/flow.webm'
```

`--attach` works on `gh pr create`, `gh pr edit`, and `gh pr comment`, not on
`gh pr review` or inline review comments. It needs push access to the repo and
does not work on GitHub Enterprise Server. Limits: 10 MB per image or GIF;
10 MB per video on free plans, 100 MB on paid. Formats: PNG, JPEG, GIF, WebP,
SVG, MP4, MOV, WebM.

If some uploads fail, gh still creates the PR with the ones that succeeded,
prints its URL, and exits non-zero. Never run `gh pr create` again. Fix the
failing file, then rerun `gh pr edit <n> --body-file body.md` with every
`--attach` again: the edit replaces the whole body, so files left out fall back
to broken local paths.

If `gh pr create` fails because the GraphQL rate limit is used up, open it
and assign it through REST, since `gh pr edit` also needs GraphQL:

```bash
gh api repos/<owner>/<repo>/pulls -f title=... -f head=... -f base=... -F body=@body.md -F draft=false
gh api repos/<owner>/<repo>/issues/<n>/assignees -f "assignees[]=$(gh api user --jq .login)"
```

If `gh pr create` printed a PR URL before failing, the PR exists: skip the
first command and only assign it. Pass `-F draft=true` only when the user said "draft". With media, run
`gh pr edit <n> --body-file body.md --attach ...` with every file once
`gh api rate_limit --jq .resources.graphql.remaining` is above 0 again.

Report the PR URL, then continue with the `babysit-pr` skill without waiting
to be asked.

Do not post a follow-up PR comment unless it serves the user's request. When a
comment is needed, use the `leaving-pr-comments` skill.
