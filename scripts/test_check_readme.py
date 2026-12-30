"""Tests for scripts/check-readme."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check-readme"


class CheckReadmeTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "tool"
        (self.root / "docs").mkdir(parents=True)
        self.write("README.md", "# tool\n\n[install](docs/install.md)\n\n```md\n```python\nsee below 🚀\n```\n")
        self.write("docs/install.md", "# Install\n\nRun it.\n")

    def write(self, name: str, text: str) -> None:
        (self.root / name).write_text(text, encoding="utf-8")

    def run_check(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.root), *args], capture_output=True, text=True, check=False
        )

    def test_clean_layout_passes_and_fences_are_ignored(self) -> None:
        proc = self.run_check()
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))

    def test_reports_each_broken_rule(self) -> None:
        self.write("README.md", "# Other\n\n## Contents\n\n![ci](https://img.shields.io/x) 🚀 see below [x](gone.md)\n")
        self.write("docs/Bad_Name.md", "no title\n")
        proc = self.run_check()
        self.assertEqual(proc.returncode, 1)
        for expected in (
            "title must be",
            "no table of contents",
            "no badges",
            "no emoji",
            "see below",
            "broken link gone.md",
            "kebab-case",
            "start with '# Title'",
            "docs/install.md: add a row",
        ):
            self.assertIn(expected, proc.stderr)

    def test_long_readme_needs_docs(self) -> None:
        self.write("README.md", "# tool\n" + "line\n" * 75)
        for path in (self.root / "docs").iterdir():
            path.unlink()
        self.assertIn("76 lines", self.run_check().stderr)

    def test_rev_reports_only_lost_words(self) -> None:
        git = ["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.com"]
        for args in (["init", "-q"], ["add", "."], ["commit", "-qm", "x"]):
            subprocess.run([*git, *args], check=True)
        self.write("docs/install.md", "# Install\n\nRun\n")
        self.assertEqual(self.run_check("--rev", "HEAD").stdout, "lost: 1 it.\n")
        self.assertEqual(self.run_check("--rev", "nope").returncode, 2)


if __name__ == "__main__":
    unittest.main()
