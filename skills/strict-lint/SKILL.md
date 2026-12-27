---
name: strict-lint
description: Set up strict lint, format, and the pre-push hook. Use when the user asks for stricter lint, lint setup, a pre-push hook, or regras mais rígidas, and when `repo-setup` reaches lint.
---

# Strict lint

The baselines in [REFERENCE.md](REFERENCE.md) come from production configs: Ruff for Python, oxlint + Ultracite for TypeScript.

## Workflow

1. **Detect the stack.** `pyproject.toml` → Ruff; `package.json` → oxlint + oxfmt; both → both. If another linter exists (ESLint, Biome, flake8, black), propose replacing it. Never run two linters on the same files.
2. **Install and inspect.** Add missing dev dependencies from `REFERENCE.md`. Check installed versions, docs, and presets in `node_modules/ultracite/config/oxlint/` before writing config, as rule names and paths shift across versions. Use `mise exec --` for Node tools when `mise.toml` is present.
3. **Apply the baseline.** Keep all enabled rule families and limits; adjust only items marked *per project* in `REFERENCE.md`.
4. **Measure first.** Run `ruff check --statistics` or `oxlint` and report findings per rule.
5. **Fix and wire hooks.** Autofix first (`ruff check --fix`, `oxlint --fix`), fix the rest manually, and point hooks at the same config used by editor and CI.

## Config rules

- **Fix code, not rules.** Disabling a rule requires a comment explaining why it misfires here (generated files, framework convention, deliberate style). "Too many findings" is never a valid reason.
- **Never raise limits to pass a check.** If existing code exceeds a baseline ceiling, list the offenders and ask whether to refactor now or cap at today's maximum.
- **No blanket suppressions.** Every `# noqa` or `oxlint-disable` must name a rule (enforced by Ruff `PGH`/`RUF100` and oxlint `reportUnusedDisableDirectives: "error"`).
- **Warnings fail.** Run oxlint with `denyWarnings: true`.
- **Keep test ignores in tests only** (`assert`, magic numbers, private access). Outside tests, `assert` is an error because `python -O` strips it.
- **Ignore generated files only:** vendored UI primitives, route trees, `wrangler types`, migrations, agent directories, each with a one-line comment naming the generator.
- **Comment budget:** one line per enabled family explaining what it catches; at most 3 sentences per disabled rule.

## Hooks

Use one native hook, `.githooks/pre-push`, and no hook framework. It runs only lint and format in check mode, plus typecheck when the project has one. Tests, build, and every other check belong in CI, which also repeats lint and format.

When the repo already has lint and lacks only the hook, do this section alone, with the commands the repo has. When it has no lint, run the whole workflow first.

- **Check, never fix.** A pre-push hook runs after the commit exists, so a rewrite would not reach the push. Fix with `pnpm fix`, or `ruff check --fix` and `ruff format`, then commit.
- **Run it once before committing it.** A hook that calls a missing command blocks every push.
- **Commit the executable bit** with `git add --chmod=+x .githooks/pre-push`. Git skips a hook that is not executable, and `core.fileMode=false` hides a plain `chmod`.
- **Enable it per clone** with `git config core.hooksPath .githooks`: Node runs it from the `prepare` script, Python lists it in the README setup.
- **Replacing a framework:** delete its config and dependency (`.pre-commit-config.yaml`, `lefthook.yml`, `husky`, `lint-staged`), and move any check the hook no longer runs to CI.

## Done

Report before/after finding counts, every disabled rule with rationale, and what the hook runs.
