# Strict lint baselines

Copy a baseline, then adapt only the parts marked **per project**.

## Python: Ruff (`pyproject.toml`)

```toml
[tool.ruff]
line-length = 100  # per project

[tool.ruff.lint]
# Each family below catches something that nobody decided to write.
preview = true
# Preview enables only the preview rules that `select` names, so a Ruff upgrade adds nothing unchosen.
explicit-preview-rules = true
select = [
    "A",     # a name that hides a builtin
    "ANN",   # a signature with no type
    "ARG",   # an unused argument
    "ASYNC", # a blocking call inside a coroutine
    "B",     # a bug pattern
    "BLE",   # an `except Exception` with no stated reason
    "C4",    # a comprehension written as a loop
    "C90",   # a function that no longer fits in one reading
    "D",     # a docstring that breaks PEP 257
    "DTZ",   # a `datetime` with no timezone
    "E",     # pycodestyle errors
    "ERA",   # code left behind as a comment
    "EXE",   # a shebang that does not match the file mode
    "F",     # pyflakes
    "FA",    # an annotation that needs `from __future__ import annotations`
    "FBT",   # a positional boolean, such as `f(True)`
    "FIX",   # a TODO, FIXME or XXX left for somebody else
    "FLY",   # a `join` that is an f-string
    "FURB",  # a stdlib call written by hand
    "G",     # a log message formatted before the logger filters it
    "I",     # import order
    "ICN",   # an unconventional import alias
    "ISC",   # two strings glued where a comma was meant
    "LOG",   # a logger misuse
    "N",     # naming
    "PERF",  # a loop that a comprehension states
    "PGH",   # a blanket `noqa` or `type: ignore` that names no code
    "PIE",   # a statement that does nothing
    "PL",    # pylint
    "PTH",   # `os.path` where `pathlib` is shorter
    "PYI",   # a return type that should be `Self`
    "RET",   # a return path stated twice
    "RSE",   # `raise X()` with empty parentheses
    "RUF",   # ruff's own, including a `# noqa` that suppresses nothing
    "S",     # bandit, including an `assert`, which `python -O` deletes
    "SIM",   # a condition written the long way
    "SLF",   # a private member reached from outside its class
    "SLOT",  # a subclass of `str`, `tuple`, or `NamedTuple` with no `__slots__`
    "T10",   # a debugger call left behind
    "T20",   # a `print` outside the code that prints
    "TID",   # a relative import
    "TRY",   # an `except` that loses its cause
    "UP",    # an idiom of an older Python
    "W",     # pycodestyle warnings
    # Preview rules.
    "FURB113", # repeated `append` instead of one `extend`
    "PLC1901", # a comparison with `""` instead of truthiness
    "PLC2701", # a private name imported from another module
    "PLC2801", # a dunder method called by hand
    "PLR0914", # too many local variables
    "PLR0916", # too many boolean expressions in one condition
    "PLR1702", # too many nested blocks
    "PLR6301", # a method that never reads `self`
    "PLW0717", # a `try` body over 5 statements, wider than the call that can fail
    "PLW1514", # a file opened with no encoding
    "RUF069",  # a float compared with `==`
]
ignore = [
    # `Any` is the honest type of a parsed JSON payload.
    "ANN401",
    # A docstring written only for the linter restates the name above it.
    "D1",
    # Ruff itself says to disable `ISC001` with `ruff format`.
    "ISC001",
]

[tool.ruff.lint.mccabe]
# Past five paths, a function holds a decision that belongs to a function of its own.
max-complexity = 5

[tool.ruff.lint.pylint]
max-bool-expr = 3
max-branches = 8
max-locals = 10
max-nested-blocks = 4
max-returns = 5
max-statements = 35

[tool.ruff.lint.pydocstyle]
convention = "pep257"

[tool.ruff.lint.flake8-tidy-imports]
ban-relative-imports = "all"

[tool.ruff.lint.per-file-ignores]
# A check suite writes expected numbers inline, reaches into the object it checks, and keeps
# the signature of what a fake replaces.
"tests/*" = [
    "ANN", "ARG", "C901", "FBT", "N801", "PLC2701", "PLC2801", "PLR0912",
    "PLR0914", "PLR0915", "PLR2004", "PLR6301", "RUF069", "S101", "SLF001", "T201",
]
# The output of a script is its purpose. Per project: list the entry points that print.
"scripts/*" = ["T201"]
```

**Per project, only with the reason written next to it.** These were justified in the source project:

| Rule | Reason there |
| --- | --- |
| `PLC0415` | each provider SDK is imported inside the function that calls it |
| `PLR0913`, `PLR0917` | constructors take each input as a keyword |
| `S311` | `random` shuffles a schedule, nothing secret |
| `S603`, `S607` | calls `git` and Python with arguments it builds itself |
| `TRY003` | the raise message belongs at the raise |
| `D401`, `N818` | naming conventions of that codebase |

Hook (`.pre-commit-config.yaml`):

```yaml
default_install_hook_types: [pre-commit, pre-push]

repos:
  - repo: local
    hooks:
      - id: ruff-check
        name: ruff check
        entry: uv run ruff check --force-exclude --fix
        language: system
        types_or: [python, pyi]
        require_serial: true
      - id: ruff-format
        name: ruff format
        entry: uv run ruff format --force-exclude
        language: system
        types_or: [python, pyi]
        require_serial: true
```

Install once per clone: `uv add --dev ruff pre-commit && uv run pre-commit install`.

## TypeScript / JavaScript: oxlint + oxfmt + Ultracite

Dev dependencies: `oxlint`, `oxlint-tsgolint` (required by `typeAware`), `oxfmt`, `ultracite`, `lefthook`.

`oxlint.config.ts`:

```ts
import { defineConfig } from "oxlint";
import antiSlop from "ultracite/oxlint/anti-slop";
import core from "ultracite/oxlint/core";
// Per project: add the presets the workspace uses, e.g. react, tanstack, astro, vitest.
import react from "ultracite/oxlint/react";

export default defineConfig({
  // In the config rather than CLI flags, so the editor and the hooks are as strict as `check`.
  // Without type information the `typescript/no-unsafe-*` and `no-floating-promises` rules never fire.
  options: {
    typeAware: true,
    denyWarnings: true,
    reportUnusedDisableDirectives: "error",
  },

  // anti-slop goes last: it switches off core rules that fight its own.
  extends: [core, react, antiSlop],

  ignorePatterns: [
    ...(core.ignorePatterns ?? []),
    // Agent tooling holds installed third-party skills and prompts, not source this repo owns.
    "**/.agents",
    "**/.claude",
    "**/.codex",
    // Per project: generated files, one comment naming each generator.
  ],

  rules: {
    // Helpers are `function` declarations; hoisting them is occasionally load-bearing.
    "func-style": "off",
    "no-use-before-define": "off",
    "react/function-component-definition": "off",

    // Key order carries meaning (schema columns, form fields); alphabetizing loses it.
    "sort-keys": "off",

    // A file or function past these is doing more than one job: split it instead.
    "max-lines": ["error", { max: 300, skipBlankLines: true, skipComments: true }],
    "max-lines-per-function": ["error", { max: 80, skipBlankLines: true, skipComments: true }],
    "max-depth": ["error", 3],
    "max-params": ["error", 3],
    complexity: ["error", 10],
    "no-console": "error",
  },
});
```

`oxfmt.config.ts`:

```ts
import { defineConfig } from "oxfmt";
import ultracite from "ultracite/oxfmt";

export default defineConfig({
  ...ultracite,
  ignorePatterns: [
    ...(ultracite.ignorePatterns ?? []),
    // Per project: generated files and hand-wrapped prose.
  ],
});
```

`package.json` scripts:

```json
"lint": "oxlint",
"check-types": "tsc --noEmit",
"prepare": "lefthook install",
"check": "oxlint && oxfmt --check .",
"fix": "oxlint --fix && oxfmt --write ."
```

`lefthook.yml`:

```yaml
# oxlint and oxfmt exit non-zero when every file they receive is ignored, so a commit
# touching only docs or only ignored files would fail without the globs and the flag.
pre-commit:
  parallel: true
  jobs:
    - name: oxlint
      glob: "*.{js,jsx,mjs,cjs,ts,tsx,mts,cts}"
      run: pnpm lint --fix --no-error-on-unmatched-pattern {staged_files}
      stage_fixed: true
    - name: oxfmt
      glob: "*.{js,jsx,mjs,cjs,ts,tsx,mts,cts,json,jsonc,css}"
      run: pnpm oxfmt --write --no-error-on-unmatched-pattern {staged_files}
      stage_fixed: true

pre-push:
  jobs:
    - name: check-types
      run: pnpm check-types
```

With husky already in the repo, keep it and put the same two commands in `lint-staged`.
