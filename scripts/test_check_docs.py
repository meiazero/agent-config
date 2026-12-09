# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown-it-py==4.3.0", "mdit-py-plugins==0.7.0", "PyYAML==6.0.4"]
# ///
"""Tests for scripts/check-docs.py."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "check-docs.py"
SPEC = importlib.util.spec_from_file_location("check_docs", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
check_docs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_docs)


class CheckDocsTests(unittest.TestCase):
    def test_catches_broken_links_and_accepts_markdown_syntax(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "foo_(bar).md").write_text("Target\n======\n\n## Section\n\n## Section\n", encoding="utf-8")
            (root / "a.md").write_text(
                "# Title\n\n"
                "Good [parens](foo_(bar).md#section).\n"
                "Good [duplicate heading](foo_(bar).md#section-1).\n"
                "Good [query](foo_(bar).md?raw=1#target).\n"
                "Bad [file](missing.md).\n"
                "Bad [apostrophe](owner's-guide.md).\n"
                'Bad [titled](missing-title.md "Open (draft").\n'
                "Bad [anchor](foo_(bar).md#nope).\n"
                "`[ignored](does-not-exist.md)`\n\n"
                "[good-ref]: foo_(bar).md#section\n"
                "[bad-ref]: missing-ref.md\n"
                "[multiline-ref]:\n"
                "  missing-next-line.md\n\n"
                "[dangling-ref]:\n"
                "```markdown\n"
                "[also ignored](does-not-exist.md#bad)\n"
                "```\n"
                "Valid after fence [ok](foo_(bar).md#section).\n",
                encoding="utf-8",
            )
            errors = check_docs.run_all(root)
            self.assertEqual(len(errors), 6, errors)
            for target in ("missing.md", "owner's-guide.md", "missing-title.md", "#nope", "missing-ref.md", "missing-next-line.md"):
                self.assertTrue(any(target in error for error in errors), errors)

    def test_rejects_invalid_yaml_and_missing_skill_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, metadata in (
                ("unclosed", 'name: demo\ndescription: "unclosed quote'),
                ("missing", "description: valid description"),
                ("wrong-type", "name: demo\ndescription: []"),
            ):
                skill = root / name / "SKILL.md"
                skill.parent.mkdir()
                skill.write_text(f"---\n{metadata}\n---\n", encoding="utf-8")
            errors = check_docs.run_all(root)
            self.assertEqual(len(errors), 3, errors)
            self.assertTrue(any("invalid YAML" in error for error in errors), errors)
            self.assertTrue(any("nonempty string: name" in error for error in errors), errors)
            self.assertTrue(any("nonempty string: description" in error for error in errors), errors)

    def test_accepts_multiline_metadata_without_editorial_limits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "SKILL.md"
            skill.write_text(
                "---\nname: arbitrary-name\ndescription: >\n  " + "long description " * 100 + "\n---\n",
                encoding="utf-8",
            )
            (root / "instructions.md").write_text("Plain text.\n" * 2000, encoding="utf-8")
            self.assertEqual(check_docs.run_all(root), [])

    def test_cli_checks_an_arbitrary_tree_and_reports_broken_images(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / "index.md"
            doc.write_text("# Documentation\n", encoding="utf-8")
            command = [sys.executable, str(SCRIPT_PATH), str(root)]
            good = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(good.returncode, 0, good.stderr)
            doc.write_text("![Missing image](missing.png)\n[Outside](../outside.md)\n", encoding="utf-8")
            bad = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(bad.returncode, 1, bad.stderr)
            self.assertIn("broken relative link: missing.png", bad.stderr)
            self.assertIn("link escapes checked directory", bad.stderr)


if __name__ == "__main__":
    unittest.main()
