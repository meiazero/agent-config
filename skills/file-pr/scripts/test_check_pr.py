"""Tests for skills/file-pr/scripts/check-pr."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "check-pr"
LOADER = importlib.machinery.SourceFileLoader("check_pr", str(SCRIPT_PATH))
SPEC = importlib.util.spec_from_loader("check_pr", LOADER)
assert SPEC is not None
check_pr = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(check_pr)


class CheckPrTests(unittest.TestCase):
    def test_valid_graphql_and_rest_shapes(self) -> None:
        gql = {
            "isDraft": False,
            "assignees": [{"login": "meiazero"}],
            "body": "Fix broken link.\n\nVerified with check.sh.\n\n— Written by Gemini 4 Neon\n",
        }
        self.assertEqual(
            check_pr.validate_pr(gql, expected_assignee="meiazero", expected_model="Gemini 4 Neon"),
            [],
        )

        rest = {
            "draft": False,
            "assignees": [{"login": "meiazero"}],
            "body": "Fix link.\n\n— Written by Gemini 4 Neon",
        }
        self.assertEqual(check_pr.validate_pr(rest), [])

    def test_rejects_malformed_shapes_and_placeholders(self) -> None:
        self.assertTrue(any("object" in e for e in check_pr.validate_pr([])))

        bad = {
            "assignees": [None],
            "body": "Summary\n\n— Written by <model>",
        }
        errs = check_pr.validate_pr(bad)
        self.assertTrue(any("isDraft" in e for e in errs))
        self.assertTrue(any("invalid entry" in e for e in errs))
        self.assertTrue(any("placeholder" in e for e in errs))

        partial_placeholder = {
            "isDraft": False,
            "assignees": [{"login": "meiazero"}],
            "body": "Summary\n\n— Written by GPT-6, <model>",
        }
        self.assertTrue(any("placeholder" in e for e in check_pr.validate_pr(partial_placeholder)))

    def test_rejects_explicit_empty_expected_flags(self) -> None:
        data = {
            "isDraft": False,
            "assignees": [{"login": "meiazero"}],
            "body": "Summary\n\n— Written by Gemini 4 Neon",
        }
        errs = check_pr.validate_pr(data, expected_assignee="", expected_model="")
        self.assertTrue(any("--assignee cannot be empty" in e for e in errs))
        self.assertTrue(any("--model cannot be empty" in e for e in errs))

    def test_checks_expected_assignee_and_model(self) -> None:
        data = {
            "isDraft": False,
            "assignees": [{"login": "someone-else"}],
            "body": "Summary\n\n— Written by Other Model",
        }
        errs = check_pr.validate_pr(
            data, expected_assignee="meiazero", expected_model="Gemini 4 Neon"
        )
        self.assertTrue(any("meiazero" in e for e in errs))
        self.assertTrue(any("Gemini 4 Neon" in e for e in errs))

    def test_draft_rejected_unless_allowed(self) -> None:
        data = {
            "isDraft": True,
            "assignees": [{"login": "meiazero"}],
            "body": "Summary\n\n— Written by Gemini 4 Neon",
        }
        self.assertTrue(any("draft" in e for e in check_pr.validate_pr(data)))
        self.assertEqual(check_pr.validate_pr(data, allow_draft=True), [])

    def test_cli_stdin_handles_rest_json_and_array_error(self) -> None:
        ok_payload = json.dumps(
            {
                "draft": False,
                "assignees": [{"login": "meiazero"}],
                "body": "Body\n\n— Written by Gemini 4 Neon",
            }
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--json-file", "-", "--assignee", "meiazero"],
            input=ok_payload,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)

        bad_proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--json-file", "-"],
            input="[]",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(bad_proc.returncode, 1)
        self.assertIn("object", bad_proc.stderr)
        self.assertNotIn("Traceback", bad_proc.stderr)


if __name__ == "__main__":
    unittest.main()
