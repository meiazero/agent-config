---
name: strict-lint
description: Set up strict lint and format. Use when the user asks for stricter lint, lint setup, or regras mais rígidas.
---

# Strict lint

A strict rule set rejects code that nobody decided to write. The baselines in [REFERENCE.md](REFERENCE.md) come from configs already running in real projects: Ruff for Python, oxlint + Ultracite for TypeScript.

## Workflow

1. **Detect the stack.** `pyproject.toml` → Ruff. `package.json` → oxlint + oxfmt. Both → both. An existing linter (ESLint, Biome, flake8, black) → propose replacing it; never run two linters over the same files.
2. **Install, then read what is installed.** Add the dev dependencies from REFERENCE.md if missing. Check the installed version, its docs, and the preset list in `node_modules/ultracite/config/oxlint/` before writing config: rule names and preset paths change between versions. In a repo with `mise.toml`, run Node tooling through `mise exec --`.
3. **Write the config from the baseline.** Keep every enabled family and every limit. Change only what REFERENCE.md marks as per project.
4. **Measure before fixing.** Run `ruff check --statistics` or `oxlint`, and report the finding count per rule.
5. **Fix, then wire the hooks.** Autofix first (`ruff check --fix`, `oxlint --fix`), then fix the rest by hand. The hooks use the same config as the editor and CI.

## Config rules

- **Fix the code, not the rule.** Turning a rule off needs a comment naming what the rule gets wrong in this repo: generated files, a framework convention, a deliberate style. "Too many findings" is not a reason.
- **Limits never rise to let a change pass.** Existing code over a baseline limit → list the offenders and ask whether to refactor now or start the ceiling at today's maximum.
- **No blanket suppressions.** Every `# noqa` or `oxlint-disable` names its rule. Ruff `PGH` and `RUF100` enforce this, as does oxlint `reportUnusedDisableDirectives: "error"`.
- **Warnings fail.** oxlint runs with `denyWarnings: true`.
- **Only tests get test ignores** (`assert`, magic numbers, private access). Outside tests, `assert` is an error: `python -O` deletes it.
- **Ignore what a tool regenerates:** vendored UI primitives, route trees, `wrangler types` output, migrations, agent directories. One comment names the generator.
- **Config comments:** one line per enabled family saying what it catches, at most 3 sentences for a disabled rule.

## Hooks

- **Python:** `.pre-commit-config.yaml` with local hooks that call `uv run ruff check --fix` and `uv run ruff format`, so the hook uses the project's pinned Ruff.
- **Node:** lefthook, or husky + lint-staged if the repo already has them. Pre-commit runs lint `--fix` and format on staged files. Pre-push runs the type check.

## Done

Report the finding count before and after, every disabled rule with its reason, and what each hook runs.
