"""Tests for skills/file-pr/scripts/check-pr."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "check-pr"
LOADER = importlib.machinery.SourceFileLoader("check_pr", str(SCRIPT_PATH))
SPEC = importlib.util.spec_from_loader("check_pr", LOADER)
assert SPEC is not None
check_pr = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(check_pr)


class CheckPrTests(unittest.TestCase):
    def test_valid_pr(self) -> None:
        data = {
            "isDraft": False,
            "assignees": [{"login": "meiazero"}],
            "body": "Fix broken link.\n\nVerified with check.sh.\n\n— Written by Gemini 4 Neon\n",
        }
        self.assertEqual(check_pr.validate_pr(data), [])

    def test_draft_rejected_unless_allowed(self) -> None:
        data = {
            "isDraft": True,
            "assignees": [{"login": "meiazero"}],
            "body": "Summary\n\n— Written by Gemini 4 Neon",
        }
        self.assertTrue(any("draft" in e for e in check_pr.validate_pr(data)))
        self.assertEqual(check_pr.validate_pr(data, allow_draft=True), [])

    def test_missing_assignee_and_footer(self) -> None:
        data = {
            "isDraft": False,
            "assignees": [],
            "body": "Summary without footer.",
        }
        errs = check_pr.validate_pr(data)
        self.assertTrue(any("assignee" in e for e in errs))
        self.assertTrue(any("Written by" in e for e in errs))

    def test_hyphen_footer_rejected(self) -> None:
        data = {
            "isDraft": False,
            "assignees": [{"login": "meiazero"}],
            "body": "Summary\n\n-- Written by Gemini 4 Neon",
        }
        self.assertTrue(any("Written by" in e for e in check_pr.validate_pr(data)))


if __name__ == "__main__":
    unittest.main()
