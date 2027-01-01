---
name: repo-setup
description: Add contributor files, size labels, and CI (PR/issue templates, CONTRIBUTING, LICENSE, SECURITY, CODEOWNERS, ci.yml) under a private or public profile. Use when setting up contributor docs, governance files, issue labels, or CI workflows.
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
| Lint and the pre-push hook | Lint, format, and types before a push | Run `strict-lint`, which owns both and keeps its own approval steps |
| `size:*` labels (GitHub, not a file) | Size of an issue or PR | Size labels below |

Below, `<agent-config>` is the repo that holds this skill. Get its path with `realpath <folder of this file>/../..`, which follows the link that installs the skill.

When the user names files, create only those. When the user asks to set up the repo, create the set of its profile. Edit existing files rather than replacing them.

## Profiles

The user's words pick the profile, then `gh repo view --json visibility --jq .visibility`. With no remote and no hint, use private. A private repo the user plans to open uses public.

| | Private | Public |
| --- | --- | --- |
| Set | PR template, issue forms, `CONTRIBUTING.md`, `ci.yml`, lint and pre-push hook, size labels if the repo is new | The private set plus `LICENSE` and `SECURITY.md`; `CODEOWNERS` with two or more maintainers |
| Style | The repo's own history, else the sections below | The repo's own history, else the sections below |
| Questions | None for the private set: choose, then report the choices | Only what the request and the repo leave open |
| Approval | Write without showing drafts | Show drafts and wait |

**Private.** Unless merged PRs already show another shape, write the PR template and issue forms from the PR template and Issue templates sections below. Add `LICENSE`, `SECURITY.md`, or `CODEOWNERS` only on request, and ask for their missing facts even here.

**Public.** Take every fact the user already gave as settled, and derive the rest where the repo shows it:

- License: the one the user named, or the one declared in `package.json`, `pyproject.toml`, or `Cargo.toml`. Otherwise ask, recommending `MIT` for a tool or library and `GPL-3.0` for research code.
- Security contact: GitHub private reporting if it is already enabled. Otherwise ask whether to enable it or use an email.
- Outside contributions: accepted, through a fork and a PR, unless the user says otherwise.

List each derived fact and its source with the drafts, so the user can correct it.

## Repos made from a template

In a repo with a remote, `gh repo view --json templateRepository --jq '.templateRepository | select(.) | .owner.login + "/" + .name'` prints the template, or nothing when there is none. With no remote or no template, skip this section. Keep what the template already ships, such as strict lint, the pre-push hook, `ci.yml`, the README, and `docs/`, and add only what the profile still lacks. When the user asked to set up the whole repo, also check, without being asked, that it still meets each standard. Skip this when they named only some files or the labels. Put each fix in its own commit:

| Standard | Check | When it falls short |
| --- | --- | --- |
| Lint, format, hook | Compare the lint config and the hook with the template's | Run `strict-lint` |
| README and `docs/` | `<agent-config>/scripts/check-readme .` | Fix each reported line |
| Database schema | Review the migrations that the template did not ship with `database-architect` | Report the findings; a schema change is separate work |

Skip a standard that has nothing to check, such as a schema with no new migration. A rule the project turned off with a comment explaining why is a decision, so leave it.

## Workflow

1. **Inspect the repo.** Run `ls -a . .github docs 2>/dev/null` and `git log --oneline -20`. Read task runners (`package.json`, `Makefile`, `mise.toml`, `pyproject.toml`) and recent merged PRs (`gh pr list --state merged --limit 5 --json title,body`) to derive checks, commit style, and PR shape.
2. **Ask for missing facts in one message,** as the profile allows: SPDX license ID (`MIT`, `Apache-2.0`) and copyright holder, security contact, and code owners, only for files being created. Never guess. Drafts may use `XPTO` (names) and `[XXX]` (values) with gaps listed in chat, but never write placeholders into `LICENSE` or `CODEOWNERS`.
3. **Draft and confirm.** In the public profile, show all drafts and wait for approval before writing or creating labels. In the private profile, go on.
4. **Write files.** If lint or the hook is part of the work, run `strict-lint` first, so `ci.yml` and `CONTRIBUTING.md` name commands that exist. If creating `LICENSE` or `CONTRIBUTING.md`, update only the corresponding README line: `License:` for `LICENSE`, and a Development link for `CONTRIBUTING.md`. Link only existing files, touch nothing else in README, and never duplicate `CONTRIBUTING.md`.
5. **Verify CI locally.** After committing, create a clean worktree (`git worktree add --detach <tmp-dir> HEAD`), install the toolchain exactly as the workflow's `uses:` steps do (matching versions, frozen install). Run each `run:` step in order with its `working-directory` and `env`. Every step must pass. When `actionlint` runs here, validate the workflows with it and fix every finding. It is recommended, not required: without it, go on and say in the report that it was not used. Then remove the worktree. Mark the hosted run unverified until `gh run list --commit <sha>` passes. If `gh api repos/<owner>/<repo>/actions/permissions --jq .enabled` returns `false`, report that no hosted run will happen.

## PR template

Match `file-pr` order: problem, solution, `Closes #N`, `Depends on #N`, and verification. Use HTML comment hints (`<!-- What broke, in one or two sentences. -->`) so unedited sections stay invisible. Omit checklists: people check boxes without verifying.

## Issue templates

Use YAML issue forms (`.yml`), not Markdown, with top-level `name`, `description`, and `body`. Mark each required field with `validations: required: true` in both profiles, although GitHub enforces it only on public repos.

- `bug.yml`: actual behavior, expected behavior, reproduction steps, and version/commit (first three required).
- `feature.yml`: problem (required) and proposed change.

Add `config.yml` only to redirect elsewhere (e.g., security contact) or disable blank issues (`blank_issues_enabled: false`).

## Size labels

One scale serves issues and PRs, because GitHub shares labels between them. The size is changed lines (additions + deletions): an estimate on an issue, the real diff on a PR.

```bash
for label in XS:0e8a16:0-9 S:5ebd3e:10-29 M:fbca04:30-99 L:fe7d37:100-499 XL:d93f0b:500-999 XXL:b60205:1,000+; do
  IFS=: read -r size color lines <<< "$label"
  gh label create "size:$size" -R <owner>/<repo> --color "$color" \
    --description "$lines changed lines (additions + deletions); an estimate on issues."
done
```

- Create them only in a new repo: `gh repo view <owner>/<repo> --json createdAt --jq .createdAt` returns a date in the last 30 days. In an older repo, create them only when the user asks for labels there.
- First run `gh label list -R <owner>/<repo> --limit 200`. If the repo already has a size or effort scale, such as `effort:S`, keep it and create nothing.
- An "already exists" error leaves that label as it was. Never pass `--force` unless the user asks to restyle labels.
- In a repo with this scale, `file-pr` labels each PR by its real diff. Whoever opens an issue labels it by estimate. Add a labeling workflow only when asked.

## CONTRIBUTING.md

Stay under ~60 lines in this order:

1. Setup: exact install commands matching the README, including the one that enables the hook.
2. Checks: exact commands CI runs so contributors can run them locally. When Actions is off, say that they are run by hand.
3. Commits: match git history, falling back to the format in `<agent-config>/scripts/check-msg --help`.
4. Issues, when the repo has the size labels: one `size:` label each, chosen by the changed lines expected.
5. Pull requests: branch naming, PR body (link to template), and merge rules (ready for review, green CI, merge method). On GitHub, merge-commit-only can also be enforced via `gh repo edit --enable-squash-merge=false --enable-rebase-merge=false`.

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

- Trigger on `pull_request` and pushes to the default branch (`gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`). Leave `pull_request` without a branch filter: a stacked pull request needs its own green run. Filter paths only when no check reads them, and never for a check that a ruleset requires, which would wait forever.
- Set `permissions: contents: read`, a `concurrency` group with `cancel-in-progress: true`, and job `timeout-minutes`.
- Install the toolchain from the repo's version file (`jdx/mise-action` for `mise.toml`, or the setup action reading `.nvmrc`/`.python-version`). Install frozen (`pnpm install --frozen-lockfile`, `uv sync --locked`).
- Start without a cache. Add one only when three runs with it and three without show that it saves more time than its restore and save take. The pnpm store, the browsers, and CUDA wheels lose. Install the CPU build of torch instead, after checking that no test needs a GPU or skips without one. Compiled Rust dependencies win: save them only on the default branch, since a pull request cannot read the cache of another one.
- Drop a build only when another step of the same run makes the same one and fails when it breaks, such as an e2e suite that starts by building the app. Otherwise keep it, even when nobody downloads the result. Packaging and publishing stay in the release workflow.
- Split a job when the answer comes sooner by more than the setup it repeats, such as e2e beside unit tests. On a private repo each job is billed in whole minutes, so lint that takes seconds joins the tests.
- Upload a report only when its test failed.
- Run only the repo's existing local check commands using the same names contributors type. Never introduce CI-only checks.
- Pin every action to a commit SHA with the version in a trailing comment (`uses: actions/checkout@<sha> # v7.0.1`). Take the newest release that is at least 7 days old, from `gh release list -R <owner>/<action>`, and its SHA with `gh api repos/<owner>/<action>/commits/<tag> --jq .sha`.
- Pass `actionlint` and `crosgha --persona pedantic .` with no finding, or ignore one on its line with the reason.
- Keep deploys out of `ci.yml`; put them in a separate workflow only when asked.

A repo made from a template may already have `ci.yml`: keep it. Flag any file that belongs in the template instead of only this repo.
