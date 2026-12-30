# Contributing

To report a vulnerability, follow [SECURITY.md](SECURITY.md) instead of opening an issue.

## Setup

You need Git, Bash, Python 3.12 or later, Node.js, and [uv](https://docs.astral.sh/uv/). Fork the repo, clone your fork, and enable the pre-push hook:

```sh
git config core.hooksPath .githooks
```

The hook checks lint and format. You do not need `scripts/install.sh` to contribute; with `--apply` it replaces your own agent setup.

## Checks

```sh
scripts/check.sh
```

CI runs the same script on every pull request. While the `ci` workflow is disabled, run it by hand and report the result in the pull request.

To fix lint and format:

```sh
uvx ruff@0.17.8 check --fix .
uvx ruff@0.17.8 format .
```

## Commits

Write `<type>(<scope>): <description>`, with the scope optional and the type one of `feat`, `fix`, `refactor`, `test`, `chore`, or `docs`. `scripts/check-msg --help` lists the full rules. Check your branch with:

```sh
scripts/check-msg --range origin/master..HEAD
```

## Pull requests

- Name the branch by type, such as `feat/install-only` or `docs/license`.
- Keep one topic per pull request and fill in the [template](.github/pull_request_template.md).
- Credit adapted third-party text or code in [NOTICE.md](NOTICE.md), with its license.
- Open it ready for review. It merges with a merge commit after the checks pass.
