# Python Style Guide — Reference

Detailed material for [SKILL.md](SKILL.md): docstrings, testing, type hints, and tooling.

## Docstrings (PEP 257)

Use action words ("Return"), not descriptions ("Returns").

One-liners for obvious functions:

```python
def foo_path():
    """Return the pathname of ``foo``."""
```

Multiline docstrings include a summary line, a usage example (when helpful), the args, and the return type/semantics — omit the return when the function returns `None`:

```python
def train(train_data):
    """Train a model to classify Foos and Bars.

    Usage::

        >>> import klassify
        >>> data = [("green", "foo"), ("orange", "bar")]
        >>> classifier = klassify.train(data)

    :param train_data: A list of tuples of the form ``(color, label)``.
    :rtype: A :class:`Classifier <Classifier>`
    """
```

Document `__init__` in the class docstring, not on the method:

```python
class Person:
    """A simple representation of a human being.

    :param name: A string, the person's name.
    :param age: An int, the person's age.
    """
    def __init__(self, name, age):
        self.name = name
        self.age = age
```

[reStructuredText](https://docutils.sourceforge.io/docs/user/rst/quickref.html) and [Sphinx](https://www.sphinx-doc.org/) can enforce these conventions.

## Testing

Strive for 100% code coverage, but don't obsess over the score.

General guidelines:
- Use long, descriptive test names — they often replace docstrings.
- Keep tests isolated: no real database or network. Use a test database that gets torn down, or mock objects.
- Prefer factories over fixtures.
- Never let an incomplete test pass silently — leave a placeholder like `assert False, "TODO: finish me"`.

### Unit tests

Focus on one tiny piece of functionality. Fast is good, but a slow test beats no test. Often one test class per class/model.

```python
import unittest

import factories


class PersonTest(unittest.TestCase):
    def setUp(self):
        self.person = factories.PersonFactory()

    def test_has_age_in_dog_years(self):
        self.assertEqual(self.person.dog_years, self.person.age / 7)
```

### Functional tests

Higher-level tests that mimic how an end user interacts with the app (web/GUI). Name the test case and method so they read as a scenario, and write the story as comments *before* the test code.

```python
import unittest


class TestAUser(unittest.TestCase):
    def test_can_write_a_blog_post(self):
        # Goes to her dashboard
        ...
        # Clicks "New Post"
        ...
        # Fills out the post form
        ...
        # Clicks "Submit"
        ...
        # Can see the new post
        ...
        assert False, "TODO: finish me"  # remove once the steps above are implemented
```

The case and method read together as: "Test A User can write a blog post". The `assert False` placeholder keeps an unfinished test from passing silently (see the general guidelines above).

## Type hints

Annotations make intent explicit and let tools catch errors before runtime — fewer guesses, less broken code.

- Annotate public functions and dataclass fields; skip the obvious (loop vars, trivial locals).
- Use built-in generics and `|` unions (`list[str]`, `dict[str, int]`, `str | None`) — not `typing.List`/`typing.Optional`.
- Reach for `dataclasses` (or `typing.NamedTuple`) instead of passing around bare dicts/tuples.
- Use `pathlib.Path` as the type for filesystem paths, not `str`.
- Type-check with a tool (`mypy` or `pyright`); annotations you never check tend to drift.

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

## Tooling

Let tools enforce style and catch slop deterministically — don't hand-format or argue over style in review.

- **Format**: `black .` (or `ruff format .`). Black is opinionated with very few knobs — there's nothing to argue about in review.
- **Lint + import sorting**: `ruff check --fix .`. Ruff is fast and replaces flake8/isort/pyupgrade and more.
- **Type-check**: `mypy .` or `pyright`.

Wire them into pre-commit / CI so unformatted or unlinted code can't land. A minimal `pyproject.toml`:

```toml
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"]  # pycodestyle, pyflakes, isort, pyupgrade, bugbear

[tool.black]
line-length = 100
```

## Source

Adapted from [*A Guide of Best Practices for Python*](https://gist.github.com/ruimaranhao/4e18cbe3dad6f68040c32ed6709090a3) (IST), inspired by [PEP 20](https://peps.python.org/pep-0020/), [PEP 8](https://peps.python.org/pep-0008/), [PEP 257](https://peps.python.org/pep-0257/), and [The Hitchhiker's Guide to Python](https://docs.python-guide.org/).
