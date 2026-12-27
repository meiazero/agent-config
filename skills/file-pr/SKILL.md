---
name: file-pr
description: Open a concise pull request, with screenshots or a recording when the change is visual. Use before opening any pull request (`gh pr create` or a PR tool), whether the user asked or you decided to.
---

# File PR

## Before filing

1. If on the default branch, create a typed branch first (`feat/`, `fix/`, `docs/`...). Give independent items one worktree and one PR each.
2. Check for an existing PR on this branch via `gh pr view --json number,url,isDraft`. If one exists, update it with `gh pr edit` instead of opening another.
3. Review the diff against the base branch (usually `origin/main`) to confirm it matches the goal, then push with configured hooks enabled. Fix hook failures and retry; without hooks, checks may run after the push.
4. When the global rule calls for it, run the post-push review (never block the push waiting for it): have a subagent check the pushed diff for implementation bugs, and push confirmed findings as follow-up commits. Instruct it to also check beyond the diff:
   - **Bug fix:** search for other sites with the same mistake. Fix those inside the PR's scope; leave the rest as a review comment after opening.
   - **Changed data shape** (API field, payload, schema, file format): list every consumer and confirm each handles the new shape.
   - **Regression test:** verify it fails on its assertion without the fix (import errors or missing symbols do not count).

## Title

PR titles typically become merge commit subjects, so match the repo's history and recently merged PRs. Write concise, human-readable titles that state why the change matters:

BAD

> ❌ perf(server): negotiate permessage-deflate on the websocket

GOOD

> ✅ perf(server): cut websocket frame size by 70%+ with gzipping

## Description

Open with the problem in plain words, based on the user's original prompt,
then explain the solution in a sentence or two. Never lead with an implementation
inventory:

BAD

> ❌ Removed implicit workspace carry-over from every "new thread" entry point (cmd+n / cmd+shift+o, sidebar v1/v2 buttons, command palette). New threads inherit only the project from context; branch, worktree, and env mode always come from the configured defaults. Deleted buildContextualThreadOptions, startNewThreadInProjectFromContext, and the v1 sidebar's seed-context machinery.

GOOD

> ✅ My "new worktree" default was ignored when starting new threads on existing worktrees. Super unintuitive. Now your preferences always apply.

Then add, each on its own line when applicable:

- `Closes #N` (one per resolved issue).
- `Depends on #N` (when another PR must merge first).
- One short line on how you verified the change.

End with `— Written by <model>` using the exact public model name and version reported by the harness. Also name the models of subagents that wrote any part of the change. Fall back to the harness name if unavailable, and never guess.

Write in English.

## Screenshots and recordings

For visible changes (UI, layout, animation, user flow), attach visual proof; skip when there is nothing to show.

1. **Capture.** In T3 Code, use `preview_snapshot` (`save=true`) for PNGs or `preview_recording_start` / `preview_recording_stop` for video; elsewhere use the harness's browser or screenshot tool. Under `ship`, use the captures it saved. Otherwise never start the dev server: if it is not running, ask the user to start it.
2. **Optimize images to WebP** via ImageMagick: `convert in.png -strip -resize '1600x>' -quality 80 -define webp:method=6 out.webp` (strips metadata, downscales only if wider than 1600 px). Check that the smallest text remains legible; rerun with `-quality 90` if not. Leave GIFs untouched.
3. **Compress videos to VP9 WebM** via ffmpeg: `ffmpeg -i in.webm -vf "scale='min(1280,iw)':-2" -c:v libvpx-vp9 -crf 36 -b:v 0 -row-mt 1 -an out.webm` (caps width at 1280 px, strips audio). Extract one frame (`ffmpeg -ss <sec> -i out.webm -frames:v 1 frame.png`) to confirm legibility. If over 10 MB, try `-crf 42`, then `-r 15`, then trim to the relevant clip.
4. **Embed in the body** using local paths: `![Login error state](./shots/login-error.webp)`. Put videos in their own paragraph (`![](./shots/flow.webm)`) so GitHub renders a player.

Keep capture files out of git.

## Filing

Before submitting, check the title, description, quotes, and every attachment for secrets or private details: anyone with repo access can view uploads.

Open ready for review, never as draft, unless the user explicitly said "draft". In T3 Code, `pull_request_create` does not take an assignee, so follow immediately with `gh pr edit <n> --add-assignee @me`.

Attach media with `--attach` (`gh` 2.99.0+, repeatable, up to 50 per command). `gh` uploads files and rewrites matching local references to hosted URLs; unreferenced files append to the end.

```bash
gh pr create --assignee @me --title "<title>" --body-file body.md \
  --attach './shots/login-error.webp#Login error state' \
  --attach './shots/flow.webm'
```

`--attach` works on `gh pr create`, `gh pr edit`, and `gh pr comment` (not `gh pr review` or inline comments). It requires push access and does not work on GitHub Enterprise Server. Limits: 10 MB per image/GIF; 10 MB per video on free plans (100 MB paid). Formats: PNG, JPEG, GIF, WebP, SVG, MP4, MOV, WebM.

On partial upload failure, `gh` still creates the PR with successful uploads, prints the URL, and exits non-zero. Do not re-run `gh pr create`; fix the bad file and run `gh pr edit <n> --body-file body.md` with *all* `--attach` flags again (editing replaces the full body, so omitted files break).

If `gh pr create` fails due to GraphQL rate limits, create and assign via REST (`gh pr edit` also uses GraphQL):

```bash
gh api repos/<owner>/<repo>/pulls -f title=... -f head=... -f base=... -F body=@body.md -F draft=false
gh api repos/<owner>/<repo>/issues/<n>/assignees -f "assignees[]=$(gh api user --jq .login)"
```

If `gh pr create` already printed a URL before failing, skip the first command and only assign. Pass `-F draft=true` only when asked for a draft. For media, run `gh pr edit <n> --body-file body.md --attach ...` with all files once `gh api rate_limit --jq .resources.graphql.remaining` is above 0.

Report the PR URL, run `scripts/check-pr <n> --assignee "$(gh api user --jq .login)"` (pass `--allow-draft` if draft was requested; under GraphQL rate limits pipe REST JSON via `gh api repos/<owner>/<repo>/pulls/<n> | scripts/check-pr --json-file - --assignee "$(gh api user --jq .login)"`) to confirm assignee, draft state, and the `— Written by <model>` footer. Then proceed immediately to `babysit-pr` without waiting to be asked.

Post follow-up PR comments only when needed for the request, via `leaving-pr-comments`.
