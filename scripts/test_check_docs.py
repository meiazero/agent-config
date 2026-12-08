"""Tests for scripts/check-docs.py."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "check-docs.py"
SPEC = importlib.util.spec_from_file_location("check_docs", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
check_docs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_docs)


class CheckDocsTests(unittest.TestCase):
    def test_catches_broken_link_and_anchor_while_ignoring_code_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text(
                "# Title\n\n"
                "## Real section\n\n"
                "Good [link](b.md#target-heading).\n"
                "Bad [file](missing.md).\n"
                "Bad [anchor](b.md#nope).\n"
                "`[ignored](does-not-exist.md)`\n\n"
                "```markdown\n"
                "[also ignored](does-not-exist.md#bad)\n"
                "```\n",
                encoding="utf-8",
            )
            (root / "b.md").write_text("# Doc\n\n## Target heading\n", encoding="utf-8")

            errs = check_docs.check_markdown_links(root)
            self.assertEqual(len(errs), 2)
            self.assertTrue(any("missing.md" in e for e in errs))
            self.assertTrue(any("#nope" in e for e in errs))

    def test_catches_frontmatter_name_mismatch_and_long_description(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "skills" / "demo"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\n"
                "name: wrong-name\n"
                f"description: {'x' * 360}\n"
                "---\n\n# Demo\n",
                encoding="utf-8",
            )
            errs = check_docs.check_skills(root)
            self.assertEqual(len(errs), 2)

    def test_catches_security_audit_promotion_block_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sa = root / "skills" / "security-audit"
            sa.mkdir(parents=True)
            (sa / "HUNTING.md").write_text(
                "```text\nArtifact promotion procedure (trusted parent-side code only):\nstep 1\n```\n",
                encoding="utf-8",
            )
            (sa / "VALIDATION-AND-REPORTING.md").write_text(
                "```text\nArtifact promotion procedure (trusted parent-side code only):\nstep 2\n```\n",
                encoding="utf-8",
            )
            errs = check_docs.check_security_audit_sync(root)
            self.assertEqual(len(errs), 1)
            self.assertIn("differs", errs[0])


if __name__ == "__main__":
    unittest.main()
