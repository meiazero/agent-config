"""Tests for skills/commit/scripts/check-msg."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "check-msg"
LOADER = importlib.machinery.SourceFileLoader("check_msg", str(SCRIPT_PATH))
SPEC = importlib.util.spec_from_loader("check_msg", LOADER)
assert SPEC is not None
check_msg = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(check_msg)


class CheckMsgTests(unittest.TestCase):
    def test_valid_subject_cli_flag_and_leading_blank_lines(self) -> None:
        raw = "\n# editor comment\n\nfix(cli): accept --fix flag and ⎋ shortcut\n\n"
        self.assertEqual(check_msg.validate_message(raw), [])

    def test_valid_breaking_with_body_and_hyphenated_scope(self) -> None:
        msg = (
            "refactor(agents-md-audit)!: report byte counts in audit output\n\n"
            "Clients enforce byte limits, so printing UTF-8 bytes catches overruns.\n"
            "# git comment ignored\n"
        )
        self.assertEqual(check_msg.validate_message(msg), [])

    def test_rejects_bad_prefix_and_uppercase(self) -> None:
        errs = check_msg.validate_message("update(api): Add endpoint")
        self.assertTrue(any("subject must match" in e for e in errs))

        errs = check_msg.validate_message("feat(api): Add endpoint")
        self.assertTrue(any("lowercase" in e for e in errs))

    def test_rejects_long_subject_and_unwrapped_body(self) -> None:
        long_subject = "feat(core): " + "a" * 60
        errs = check_msg.validate_message(long_subject)
        self.assertTrue(any("under 72" in e for e in errs))

        long_body = "fix(core): short subject\n\n" + ("word " * 16).strip()
        errs = check_msg.validate_message(long_body)
        self.assertTrue(any("exceeds 72" in e for e in errs))

    def test_rejects_ai_mentions_coauthor_emojis_and_dashes(self) -> None:
        for bad in (
            "docs: polish guide with Claude",
            "feat: let AI summarize diffs",
            "fix: drop broken agent loop",
            "chore: add helper\n\nCo-Authored-By: Bot <bot@example.com>",
            "feat: launch feature 🚀",
            "feat: step 1️⃣ complete",
            "feat: fast-forward ⏩ sync",
            "fix: tighten check — avoid drift",
            "fix: tighten check – avoid drift",
            "fix: tighten check -- avoid drift",
        ):
            self.assertTrue(check_msg.validate_message(bad), f"expected error for {bad!r}")

    def test_cli_stdin_exit_codes(self) -> None:
        ok = subprocess.run(
            [sys.executable, str(SCRIPT_PATH)],
            input="\nfix(cli): strip leading blank lines\n",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok.returncode, 0, ok.stderr)

        bad = subprocess.run(
            [sys.executable, str(SCRIPT_PATH)],
            input="feat: ship 1️⃣ release\n",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(bad.returncode, 1)
        self.assertIn("emoji", bad.stderr)


if __name__ == "__main__":
    unittest.main()
