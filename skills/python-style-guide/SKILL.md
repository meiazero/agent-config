---
name: python-style-guide
description: Write idiomatic Python. Use when the user asks to write, review, or refactor Python.
---

# Python Style Guide

Apply these rules whenever you write, review, or refactor Python. Follow [PEP 8](https://peps.python.org/pep-0008/) when sensible, and let the Zen of Python ([PEP 20](https://peps.python.org/pep-0020/)) settle ties: *explicit beats implicit, readability counts, now beats never.* Fix bad design, wrong decisions, and poor code as soon as you spot it — anybody can fix anything. Test ruthlessly and write docs for new features; but remember *Human-Driven Development* matters even more than Test-Driven Development.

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

## Type hints

Annotate function signatures and dataclass fields. Use built-in generics and `|` unions (Python 3.10+), not `typing.List`/`Optional`. See [REFERENCE.md](REFERENCE.md) for dataclasses and type-checking.

```python
def parse(rows: list[str], limit: int | None = None) -> dict[str, int]:
    ...
```

## Equality checks

Don't compare to `True`/`False`/`None` with `==`. Use truthiness, or `is` for `None`.

```python
if attr: ...          # not: if attr == True
if not attr: ...      # not: if attr == False
if attr is None: ...  # not: if attr == None
```

## Comprehensions

Prefer a comprehension over building a list with an explicit `append` loop.

```python
big_numbers = [n for n in numbers if n > 4]   # not: a for-loop that calls big_numbers.append(n)
```

## Strings

Prefer f-strings over `%`, `str.format()`, or `+` concatenation: `f"Hello, {name}!"`.

## Context managers

Use `with` when opening files — and any resource that needs cleanup — so it's closed even if an error is raised.

```python
with open('file.txt') as f:
    process(f)
```

## Filesystem paths

Use `pathlib`, not `os.path` string-joining — `from pathlib import Path`, then `config = Path.home() / ".config" / "app.toml"`.

## Imports

- Prefer whole modules over individual symbols for your own packages: `import canteen.sessions`, then `canteen.sessions.get_session(...)`. This avoids circular imports and keeps each name's origin clear. Exceptions: names imported by convention (`from pathlib import Path`, `from dataclasses import dataclass`, `from typing import ...`), and third-party libraries whose docs say to import symbols.
- Put all imports at the top, in three groups separated by a blank line: standard library, then third-party, then local source tree.

## Comments

Use them sparingly — prefer readable code and small, well-named functions over comments.

```python
def is_stop_sign(sign):
    return sign.color == 'red' and sign.sides == 8

if is_stop_sign(sign):   # not: # If the sign is a stop sign ...
    stop()
```

Never write a comment that just restates the code (`count += 1  # increment count`), and delete commented-out code instead of leaving it behind — version control remembers it. When you do write a comment, write it well — *Strunk and White apply* (PEP 8).

## Formatting

- Indentation: be consistent above all — that matters more than any specific tab stop. Tabs or spaces is up to you, though PEP 8 uses 4 spaces and a formatter (see Tooling) settles it for you. (A tab's width varies by editor; a space is always one column.)
- Line length of 80–100 characters is fine; don't stress. Use parentheses for line continuations, not backslashes.

## Tooling

Don't hand-format or eyeball style — let tools enforce it deterministically. Format with **Black** (or `ruff format`); lint and sort imports with **Ruff** (`ruff check --fix`). Run them before committing and treat their output as the style source of truth. See [REFERENCE.md](REFERENCE.md) for commands and a minimal config.

## Docstrings & testing

Write docstrings per [PEP 257](https://peps.python.org/pep-0257/) and test ruthlessly. See [REFERENCE.md](REFERENCE.md) for docstring templates and unit/functional test patterns.
