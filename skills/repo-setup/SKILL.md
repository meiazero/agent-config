---
name: repo-setup
description: Add contributor files and CI (PR/issue templates, CONTRIBUTING, LICENSE, SECURITY, CODEOWNERS, ci.yml). Use when setting up contributor docs, governance files, or CI workflows.
---

# Repo setup

These files document how contributions enter the repo, and CI enforces it. Reflect what the repo already does; never invent process.

## Files

| File | Purpose | Source of truth |
| --- | --- | --- |
| `.github/pull_request_template.md` | PR body skeleton | Recent merged PRs, else `file-pr` |
| `.github/ISSUE_TEMPLATE/bug.yml`, `feature.yml` | Issue forms | Questions below |
| `CONTRIBUTING.md` | Setup, checks, commit and PR rules | Repo scripts and history |
| `LICENSE` | License text | GitHub license API, else SPDX list |
| `SECURITY.md` | Private vulnerability reporting | User input and repo releases |
| `.github/CODEOWNERS` | Path review owners | User input (never guessed) |
| `.github/workflows/ci.yml` | Lint, types, tests, and build on PRs | Repo's existing check commands |

Create only requested files. Edit existing files rather than replacing them.

## Workflow

1. **Inspect the repo.** Run `ls -a . .github docs 2>/dev/null` and `git log --oneline -20`. Read task runners (`package.json`, `Makefile`, `mise.toml`, `pyproject.toml`) and recent merged PRs (`gh pr list --state merged --limit 5 --json title,body`) to derive checks, commit style, and PR shape.
2. **Ask for missing facts in one message:** SPDX license ID (`MIT`, `Apache-2.0`) and copyright holder, security contact, and code owners, only for files being created. Never guess. Drafts may use `XPTO` (names) and `[XXX]` (values) with gaps listed in chat, but never write placeholders into `LICENSE` or `CODEOWNERS`.
3. **Draft and confirm.** Show all drafts and wait for approval before writing.
4. **Write files.** If creating `LICENSE` or `CONTRIBUTING.md`, update only the corresponding README line: `License:` for `LICENSE`, and a Development link for `CONTRIBUTING.md`. Link only existing files, touch nothing else in README, and never duplicate `CONTRIBUTING.md`.
5. **Verify CI locally.** After committing, create a clean worktree (`git worktree add --detach <tmp-dir> HEAD`), install the toolchain exactly as the workflow's `uses:` steps do (matching versions, frozen install). Run each `run:` step in order with its `working-directory` and `env`. Every step must pass. Validate the workflows with `crosgha .github/workflows` and fix every finding. Also run `actionlint` if installed: crosgha 0.26.3 does not report an unknown event, an invalid cron, an unknown runner label or action input, or a malformed expression. Then remove the worktree. Mark the hosted run unverified until `gh run list --commit <sha>` passes.

## PR template

Match `file-pr` order: problem, solution, `Closes #N`, `Depends on #N`, and verification. Use HTML comment hints (`<!-- What broke, in one or two sentences. -->`) so unedited sections stay invisible. Omit checklists: people check boxes without verifying.

## Issue templates

Use YAML issue forms (`.yml`), not Markdown, with top-level `name`, `description`, and `body`. (`validations: required: true` applies only on public repos.)

- `bug.yml`: actual behavior, expected behavior, reproduction steps, and version/commit (first three required).
- `feature.yml`: problem (required) and proposed change.

Add `config.yml` only to redirect elsewhere (e.g., security contact) or disable blank issues (`blank_issues_enabled: false`).

## CONTRIBUTING.md

Stay under ~60 lines in this order:

1. Setup: exact install commands matching the README.
2. Checks: exact commands CI runs so contributors can run them locally.
3. Commits: match git history, falling back to the format in `~/Projects/tools/agent-config/scripts/check-msg --help`.
4. Pull requests: branch naming, PR body (link to template), and merge rules (ready for review, green CI, merge method). On GitHub, merge-commit-only can also be enforced via `gh repo edit --enable-squash-merge=false --enable-rebase-merge=false`.

Link to existing docs rather than copying them.

## LICENSE

Never write license text by hand. List GitHub's lowercase keys via `gh api licenses --jq '.[].key'` (`mit`, `apache-2.0`, `gpl-3.0`) and fetch text with `gh api licenses/<key> --jq .body`. For variants GitHub omits (e.g., `GPL-3.0-only`), fetch `https://raw.githubusercontent.com/spdx/license-list-data/main/text/<SPDX-ID>.txt`. Fill placeholders (`[year]`, `[fullname]`) with `date +%Y` and the confirmed holder.

## SECURITY.md

- Point to GitHub private vulnerability reporting (`https://github.com/<owner>/<repo>/security/advisories/new`) only if `gh api repos/<owner>/<repo>/private-vulnerability-reporting` returns `"enabled":true`; otherwise use the user's contact. Never direct reports to public issues.
- Specify required details: affected version/commit, reproduction steps, and impact.
- Add a supported-versions table only if the repo publishes releases (`gh release list --limit 5`).
- State a response time only if provided by the user.
- Enabling private reporting (`gh api -X PUT repos/<owner>/<repo>/private-vulnerability-reporting`) mutates repo settings and applies only to public repos, so ask first. A 404 indicates a private repo or insufficient permissions.

## CODEOWNERS

- GitHub reads the first of `.github/CODEOWNERS`, `CODEOWNERS`, or `docs/CODEOWNERS`. Edit whichever exists; create `.github/CODEOWNERS` only if none exist. Last match wins, so put the catch-all `*` first.
- Owners are GitHub handles or visible `@org/team` names with write access. Because GitHub notifies listed owners, confirm every handle with the user (`git shortlog -sn HEAD -- <path>` can suggest candidates).
- Use directory patterns instead of file lists (e.g., `/apps/api/ @org/backend`).
- After pushing, verify syntax via `gh api -X GET repos/<owner>/<repo>/codeowners/errors -f ref=<branch> --jq .errors`, which must return `[]` (404 means missing file, wrong ref, or no access).

## CI workflow

- Trigger on `pull_request` and pushes to the default branch (`gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`).
- Set `permissions: contents: read`, a `concurrency` group with `cancel-in-progress: true`, and job `timeout-minutes`.
- Install the toolchain from the repo's version file (`jdx/mise-action` for `mise.toml`, or the setup action reading `.nvmrc`/`.python-version`). Cache by lockfile and install frozen (`pnpm install --frozen-lockfile`, `uv sync --locked`).
- Run only the repo's existing local check commands using the same names contributors type. Never introduce CI-only checks.
- Pin every action to a commit SHA with the version in a trailing comment (`uses: actions/checkout@<sha> # v7.0.1`). Look up the latest tag with `gh release view -R <owner>/<action> --json tagName` and its SHA with `gh api repos/<owner>/<action>/commits/<tag> --jq .sha`.
- Keep deploys out of `ci.yml`; put them in a separate workflow only when asked.

The owner's template repositories (see `new-project`) already ship `ci.yml`. Flag any file that belongs in the template instead of only this repo.
