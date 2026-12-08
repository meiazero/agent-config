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
    def test_catches_broken_inline_and_reference_links_and_accepts_parens(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "foo_(bar).md").write_text("# Target\n\n## Section\n", encoding="utf-8")
            (root / "a.md").write_text(
                "# Title\n\n"
                "Good [parens](foo_(bar).md#section).\n"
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

            errs = check_docs.check_markdown_links(root)
            self.assertEqual(len(errs), 6, errs)
            self.assertTrue(any("missing.md" in e for e in errs))
            self.assertTrue(any("owner's-guide.md" in e for e in errs))
            self.assertTrue(any("missing-title.md" in e for e in errs))
            self.assertTrue(any("#nope" in e for e in errs))
            self.assertTrue(any("missing-ref.md" in e for e in errs))
            self.assertTrue(any("missing-next-line.md" in e for e in errs))

    def test_rejects_unclosed_quotes_and_block_scalars_in_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s1 = root / "skills" / "unclosed"
            s1.mkdir(parents=True)
            (s1 / "SKILL.md").write_text(
                '---\nname: unclosed\ndescription: "unclosed quote\n---\n',
                encoding="utf-8",
            )
            s2 = root / "skills" / "multiline"
            s2.mkdir(parents=True)
            (s2 / "SKILL.md").write_text(
                "---\nname: multiline\ndescription: |2- # comment\n  a long block scalar\n---\n",
                encoding="utf-8",
            )
            s3 = root / "skills" / "escaped"
            s3.mkdir(parents=True)
            (s3 / "SKILL.md").write_text(
                '---\nname: escaped\ndescription: "unclosed escape\\"\n---\n',
                encoding="utf-8",
            )
            s4 = root / "skills" / "valid-comment"
            s4.mkdir(parents=True)
            (s4 / "SKILL.md").write_text(
                '---\nname: valid-comment\ndescription: "Valid description" # trailing comment\n---\n',
                encoding="utf-8",
            )
            errs = check_docs.check_skills(root)
            self.assertEqual(len(errs), 3, errs)
            self.assertTrue(any("unclosed" in e for e in errs), errs)
            self.assertTrue(any("multiline block scalar" in e for e in errs), errs)
            self.assertFalse(any("valid-comment" in e for e in errs), errs)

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
