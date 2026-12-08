---
name: python-style-guide
description: Write idiomatic Python. Use when the user asks to write, review, or refactor Python.
---

# Python Style Guide

Follow [PEP 8](https://peps.python.org/pep-0008/) sensibly, using [PEP 20](https://peps.python.org/pep-0020/) as tiebreaker: *explicit beats implicit, readability counts.* Ruff handles mechanical idioms (truthiness over `== True`, comprehensions, f-strings, `pathlib`); these rules cover what a linter cannot decide.

## Naming

| Kind | Convention |
|------|------------|
| variables, functions, methods, modules, packages | `lower_case_with_underscores` |
| classes, exceptions | `CapWords` |
| protected methods / internal functions | `_single_leading_underscore` |
| private methods | `__double_leading_underscore` |
| constants | `ALL_CAPS_WITH_UNDERSCORES` |

- Avoid one-letter names, especially `l`, `O`, `I`. Exception: short blocks where the meaning is obvious (`for e in elements:`).
- Avoid redundant labels: `audio.Core()`, not `audio.AudioCore()`.
- Prefer reverse notation for related names: `elements`, `elements_active`, `elements_defunct`.

## Types and data

- Annotate function signatures and dataclass fields; skip the obvious (loop vars, trivial locals).
- Use built-in generics and `|` unions (`list[str]`, `str | None`), not `typing.List`/`Optional`.
- Reach for `dataclasses` (or `typing.NamedTuple`) instead of passing around bare dicts or tuples.
- Use `pathlib.Path` as the type for filesystem paths, not `str`.
- Type-check with the project's checker (`mypy` or `pyright`); annotations nobody checks drift.

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Config:
    source: Path
    limit: int | None = None


def load(paths: list[Path]) -> dict[str, int]:
    ...
```

## Imports

- Prefer whole-module imports for your own packages (`import canteen.sessions`, then `canteen.sessions.get_session(...)`) to prevent circular imports and keep symbol origins clear. Exceptions: conventional imports (`from pathlib import Path`, `from dataclasses import dataclass`, `from typing import ...`) and third-party libraries whose docs import symbols directly.
- Place all imports at the top in three blank-line-separated groups: stdlib, third-party, local.

## Resources

Open files and managed resources with `with` so cleanup runs even on errors, specifying encoding explicitly: `with Path("data.txt").open(encoding="utf-8") as f:`.

## Comments and docstrings

Prefer clear code and small, well-named functions over comments. Comments and docstrings explain only the *why* in at most 3 sentences; delete restatements and commented-out code (git keeps history).

Follow [PEP 257](https://peps.python.org/pep-0257/) for docstrings: imperative summary ("Return", not "Returns") without repeating signature types (no `:param x: an int` or `:rtype:`).

## Tests

Ship one runnable check for non-trivial logic: a small `test_*.py` with plain `pytest` functions or an `assert` in `__main__`. Isolate tests from real databases and networks, and use descriptive test names instead of docstrings. Suggest unrequested tests rather than adding them unasked.

## Formatting and tooling

Let `ruff format` and `ruff check --fix` own formatting. Follow the repo's line length and wrap lines with parentheses, never backslashes. Use `strict-lint` to configure or tighten Ruff.

## Source

Adapted from [*A Guide of Best Practices for Python*](https://gist.github.com/ruimaranhao/4e18cbe3dad6f68040c32ed6709090a3) (IST), inspired by [PEP 20](https://peps.python.org/pep-0020/), [PEP 8](https://peps.python.org/pep-0008/), [PEP 257](https://peps.python.org/pep-0257/), and [The Hitchhiker's Guide to Python](https://docs.python-guide.org/).
