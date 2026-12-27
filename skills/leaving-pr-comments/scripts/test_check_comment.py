"""Tests for skills/leaving-pr-comments/scripts/check-comment."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check-comment"
HEAD = "> [!NOTE]\n> 🤖 **Haiku 5.5 responding on behalf of Ana**\n\n"


def run(text: str) -> tuple[int, str]:
    proc = subprocess.run([sys.executable, str(SCRIPT)], input=text, capture_output=True, text=True, check=False)
    return proc.returncode, proc.stderr


class CheckCommentTests(unittest.TestCase):
    def test_accepts_reply_with_fenced_code(self) -> None:
        self.assertEqual(run(HEAD + "Fixed in `a.py:3`.\n\n```md\n# not a heading\n---\n```\n"), (0, ""))

    def test_rejects_each_broken_shape(self) -> None:
        cases = {
            "Fixed.": "line 1",
            HEAD.replace("🤖 ", "") + "Fixed.": "line 2",
            HEAD.replace("Haiku 5.5", "<model>") + "Fixed.": "placeholder",
            HEAD.rstrip("\n") + "\nFixed.": "line 3",
            HEAD: "empty",
            HEAD + "## Result\nFixed.": "headings",
            HEAD + "Fixed.\n\n---\nMore.": "horizontal rule",
            HEAD + "```text\n```python\n```\n# Sneaks\n": "headings",
            HEAD + "Title\n===\n": "Setext",
            HEAD + "Fixed.\n\n— Written by Haiku 5.5": "attribution",
        }
        for text, expected in cases.items():
            with self.subTest(expected):
                code, err = run(text)
                self.assertEqual(code, 1)
                self.assertIn(expected, err)

    def test_missing_file_exits_2(self) -> None:
        proc = subprocess.run([sys.executable, str(SCRIPT), "/nonexistent.md"], capture_output=True, check=False)
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
