---
name: python-style-guide
description: Write idiomatic Python. Use when the user asks to write, review, or refactor Python.
---

# Python Style Guide

Apply these rules whenever you write, review, or refactor Python. Follow [PEP 8](https://peps.python.org/pep-0008/) when sensible, and let the Zen of Python ([PEP 20](https://peps.python.org/pep-0020/)) settle ties: *explicit beats implicit, readability counts.* Ruff enforces the mechanical idioms (truthiness over `== True`, comprehensions, f-strings, `pathlib`); these rules cover what a linter cannot decide.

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

- Prefer whole modules over individual symbols for your own packages: `import canteen.sessions`, then `canteen.sessions.get_session(...)`. This avoids circular imports and keeps each name's origin clear. Exceptions: names imported by convention (`from pathlib import Path`, `from dataclasses import dataclass`, `from typing import ...`), and third-party libraries whose docs say to import symbols.
- Put all imports at the top, in three groups separated by a blank line: standard library, then third-party, then local source tree.

## Resources

Use `with` for files and any resource that needs cleanup, so it closes even if an error is raised. Pass the encoding: `with Path("data.txt").open(encoding="utf-8") as f:`.

## Comments and docstrings

Prefer readable code and small, well-named functions over comments. A comment or docstring says only the why, in at most 3 sentences; one that restates the code gets deleted. Delete commented-out code: version control remembers it.

When a docstring is warranted, follow [PEP 257](https://peps.python.org/pep-0257/): an imperative summary line ("Return", not "Returns"). Never restate types the signature already carries (no `:param x: an int` or `:rtype:`).

## Tests

Non-trivial logic ships one runnable check: a small `test_*.py` with plain `pytest` functions, or an `assert` in a `__main__` block. Keep tests isolated from real databases and networks. Give tests long, descriptive names; they replace docstrings. Add tests the user did not ask for only as a suggestion.

## Formatting and tooling

Do not hand-format: `ruff format` and `ruff check --fix` are the style source of truth. Use the repo's configured line length; use parentheses for continuations, not backslashes. To set up or tighten Ruff, use the `strict-lint` skill instead of writing a config here.

## Source

Adapted from [*A Guide of Best Practices for Python*](https://gist.github.com/ruimaranhao/4e18cbe3dad6f68040c32ed6709090a3) (IST), inspired by [PEP 20](https://peps.python.org/pep-0020/), [PEP 8](https://peps.python.org/pep-0008/), [PEP 257](https://peps.python.org/pep-0257/), and [The Hitchhiker's Guide to Python](https://docs.python-guide.org/).
