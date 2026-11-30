---
name: repo-setup
description: Add a repository's contributor files and CI: PR template, issue templates, CONTRIBUTING, LICENSE, SECURITY, CODEOWNERS, and a CI workflow. Use when the user asks for a PR or issue template, a CONTRIBUTING guide, a license, a security policy, code owners, a CI workflow, or to set up a repo for contributors.
---

# Repo setup

These files tell a contributor how work gets into the repo, and the CI checks it. Each one states what the repo already does. None of them invents a process.

## Files

| File | Holds | Content comes from |
| --- | --- | --- |
| `.github/pull_request_template.md` | the PR body skeleton | the repo's merged PRs, else the `file-pr` skill |
| `.github/ISSUE_TEMPLATE/bug.yml`, `feature.yml` | issue forms | the questions below |
| `CONTRIBUTING.md` | setup, checks, commit and PR rules | the repo's scripts and history |
| `LICENSE` | the license text | GitHub's license API, else the SPDX list |
| `SECURITY.md` | how to report a vulnerability privately | the user, and the repo's releases |
| `.github/CODEOWNERS` | who reviews each path | the user, never guessed |
| `.github/workflows/ci.yml` | lint, types, tests, and build on every PR | the repo's own check commands |

Create only the files the user asked for. A file that already exists gets edited, never replaced.

## Workflow

1. **Read the repo.** Run `ls -a . .github docs 2>/dev/null`, and `git log --oneline -20`. Then read the task runner (`package.json` scripts, `Makefile`, `mise.toml`, `pyproject.toml`) and the last merged PRs (`gh pr list --state merged --limit 5 --json title,body`). The check commands, commit style, and PR shape all come from here.
2. **Ask what the repo can't answer, in one message:** the license as an SPDX id (`MIT`, `Apache-2.0`) and its copyright holder, the security contact, and the code owners. Ask only for the files being created. Never guess any of them. The draft may hold `XPTO` for a name and `[XXX]` for a value, with each gap listed in the report, but a file is written only once its fields are confirmed: a placeholder never reaches `LICENSE` or `CODEOWNERS`.
3. **Draft everything and show it.** Wait for approval before writing.
4. **Write the files.** When you created `LICENSE` or `CONTRIBUTING.md`, update only the matching README line, following the `readme-docs` skill's skeleton: the `License:` line for `LICENSE`, a link in the Development section for `CONTRIBUTING.md`. Link only files that exist, change nothing else in the README, and never repeat CONTRIBUTING's content there.
5. **Prove the CI.** After the commit, make a fresh checkout with `git worktree add --detach <tmp-dir> HEAD`. In it, install the toolchain the way the workflow's `uses:` steps do (same versions, frozen install), then run each `run:` step in order with its `working-directory` and `env`. Every step must pass. Run `actionlint` too when it is installed, then remove the worktree. The hosted run stays unverified until `gh run list --commit <sha>` shows it passed, so say so instead of calling the workflow done.

## PR template

Same order as the `file-pr` description: the problem, then the solution, then `Closes #N`, `Depends on #N`, and how the change was proved. Write each section as an HTML comment hint (`<!-- What broke, in one or two sentences. -->`), so an unedited section renders as nothing. Leave out checklists, since boxes get ticked without being checked.

## Issue templates

Use issue forms (`.yml`), not Markdown. Each form needs top-level `name`, `description`, and `body`. GitHub enforces `validations: required: true` only on public repos.

- `bug.yml`: what happened, what was expected, steps to reproduce, and the version or commit. Mark the first three required.
- `feature.yml`: the problem, then the proposed change. Mark the problem required.

Add `config.yml` only when there is somewhere else to send people, such as a security contact, or when the user wants blank issues off (`blank_issues_enabled: false`).

## CONTRIBUTING.md

Keep it under about 60 lines, in this order:

1. Setup: the exact install commands, the same ones as the README.
2. Checks: the commands CI runs, so a contributor runs the same thing locally first.
3. Commits: the format the history already uses. With no clear convention, use the `commit` skill's format.
4. Pull requests: branch naming, what the PR body needs (point to the template), and the merge rules (ready for review, CI green, the merge method).

Link to docs instead of copying them.

## LICENSE

Never type a license by hand. GitHub's API uses lowercase keys (`mit`, `apache-2.0`, `gpl-3.0`); list them with `gh api licenses --jq '.[].key'`, then fetch the text with `gh api licenses/<key> --jq .body`. For a license or variant the API lacks, such as `GPL-3.0-only`, take the text from `https://raw.githubusercontent.com/spdx/license-list-data/main/text/<SPDX-ID>.txt`. Fill in its placeholders, such as `[year]` and `[fullname]`, with the year from `date +%Y` and the holder from step 2.

## SECURITY.md

- Say where to report: GitHub's private vulnerability reporting, at `https://github.com/<owner>/<repo>/security/advisories/new`, only when `gh api repos/<owner>/<repo>/private-vulnerability-reporting` prints `"enabled":true`. Otherwise use the contact the user gives. Never point to public issues.
- Say what a report needs: the affected version or commit, the steps to reproduce, and the impact.
- Add a supported-versions table only when the repo publishes releases (`gh release list --limit 5`).
- State a response time only when the user gives one.
- The feature exists only on public repos, and a public repo can have it off. Turning it on with `gh api -X PUT repos/<owner>/<repo>/private-vulnerability-reporting` changes the repo, so ask first. A 404 means a private repo or no access.

## CODEOWNERS

- GitHub reads the first of `.github/CODEOWNERS`, `CODEOWNERS`, and `docs/CODEOWNERS`. Edit the one that exists. Create `.github/CODEOWNERS` only when there is none. Each line is a path pattern followed by owners. The last matching line wins, so the catch-all `*` goes first.
- Owners are GitHub handles or `@org/team`, and each needs write access to the repo. A team must also be visible. GitHub notifies everyone listed, so take every handle from the user. `git shortlog -sn HEAD -- <path>` can suggest candidates, but the user confirms each one.
- Prefer a directory to a list of files, as in `/apps/api/ @org/backend`.
- After pushing, check the pushed branch: `gh api -X GET repos/<owner>/<repo>/codeowners/errors -f ref=<branch> --jq .errors`. It must print `[]`. A 404 means no CODEOWNERS file at that ref, a wrong ref, or no access.

## CI workflow

- Trigger on `pull_request` and on `push` to the default branch. Take the branch name from `gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`.
- Set `permissions: contents: read`, a `concurrency` group with `cancel-in-progress: true`, and a `timeout-minutes` on the job.
- Install the toolchain from the repo's version file: `jdx/mise-action` when `mise.toml` exists, otherwise the setup action that reads the repo's version file (`.nvmrc`, `.python-version`). Cache dependencies by the lockfile, and install them frozen (`pnpm install --frozen-lockfile`, `uv sync --locked`).
- Each step runs one of the repo's own check commands, under the same name a contributor would type. Never add a check the repo doesn't already run locally.
- Pin every action by commit SHA, with the version in a trailing comment: `uses: actions/checkout@<sha> # v7.0.1`. Look up the latest tag with `gh release view -R <owner>/<action> --json tagName`, then its SHA with `gh api repos/<owner>/<action>/commits/<tag> --jq .sha`.
- Keep deploys out of `ci.yml`. A deploy goes in its own workflow, and only when the user asks for one.

The owner's template repositories (see the `new-project` skill) already ship a `ci.yml`. A file that every new project should get belongs in the template, so say so when one comes up.
