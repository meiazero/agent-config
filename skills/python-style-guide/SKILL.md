---
name: python-style-guide
description: Write idiomatic Python. Use when the user asks to write, review, or refactor Python.
---

# Python Style Guide

**Check Ruff first.** If the repo has a `pyproject.toml` without Ruff configured, follow the repo's existing style, finish the task, and then suggest setting up Ruff through `strict-lint` in one line. When Ruff is present, let `ruff check --fix` and `ruff format` enforce these mechanical rules (`N` naming, `UP` typing syntax, `I` import order, `SIM115`/`PLW1514` `with` + UTF-8 encoding, `PTH` `pathlib`, `D401` imperative docstrings, `S101` no `assert` outside tests).

These rules cover only judgment calls a linter cannot make ([PEP 20](https://peps.python.org/pep-0020/): *explicit beats implicit, readability counts*):

- **Naming:** avoid redundant module prefixes (`audio.Core()`, not `audio.AudioCore()`), cryptic one-letter names (`l`, `O`, `I`), and use reverse notation for related names (`elements`, `elements_active`, `elements_defunct`).
- **Types and data:** annotate function signatures and dataclass fields (skip obvious loop vars/locals). Prefer `dataclasses` or `NamedTuple` over bare dicts/tuples. Type filesystem paths as `pathlib.Path`, not `str`. Run the project's type checker (`mypy` or `pyright`).
- **Imports:** prefer whole-module imports for your own packages (`import canteen.sessions` → `canteen.sessions.get_session(...)`) to avoid circular imports and keep origins explicit. Exceptions: conventional imports (`Path`, `dataclass`, `typing`) and third-party libraries whose docs import symbols directly.
- **Docstrings:** omit signature-duplicated types (no `:param x: int` or `:rtype:`); follow the global comment rule (match the project's convention; otherwise *why*-only, at most 3 sentences).
- **Tests:** place runnable checks in `tests/test_*.py`, isolated from real databases and networks, with descriptive test names instead of docstrings. Never `assert` outside `tests/`: it fails Ruff `S101` and is stripped by `python -O`.

## Source

Adapted from [*A Guide of Best Practices for Python*](https://gist.github.com/ruimaranhao/4e18cbe3dad6f68040c32ed6709090a3) (IST), [PEP 20](https://peps.python.org/pep-0020/), [PEP 8](https://peps.python.org/pep-0008/), and [PEP 257](https://peps.python.org/pep-0257/).
