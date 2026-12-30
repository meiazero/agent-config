"""Tests for scripts/check-msg."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import subprocess
import sys
import tempfile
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


class CheckRangeTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = tmp.name
        self.git("init", "-q", "-b", "main")
        self.start = self.commit("chore: start")

    def git(self, *args: str) -> str:
        command = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args]
        return subprocess.run(command, cwd=self.repo, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, message: str) -> str:
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def check(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT_PATH), *args], cwd=self.repo, capture_output=True, text=True, check=False
        )

    def test_names_each_rejected_commit(self) -> None:
        good, bad = self.commit("fix: one thing"), self.commit("Broken subject")
        proc = self.check("--range", f"{self.start}..HEAD")
        self.assertEqual(proc.returncode, 1)
        self.assertIn(bad[:12], proc.stderr)
        self.assertNotIn(good[:12], proc.stderr)

    def test_hash_line_in_a_commit_is_not_a_comment(self) -> None:
        self.commit("#wip\nfeat: hidden subject")
        self.assertEqual(self.check("--range", f"{self.start}..HEAD").returncode, 1)

    def test_unreadable_file_exits_2(self) -> None:
        path = Path(self.repo) / "latin.txt"
        path.write_bytes(b"fix: a\xe7\xe3o\n")
        self.assertEqual(self.check(str(path)).returncode, 2)
        self.assertEqual(self.check("missing.txt").returncode, 2)

    def test_skips_merge_commits(self) -> None:
        self.git("checkout", "-q", "-b", "side")
        self.commit("fix: one thing")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "Merge branch side", "side")
        proc = self.check(f"--range={self.start}..HEAD")
        self.assertEqual((proc.returncode, proc.stdout), (0, "checked 1 commits\n"))

    def test_bad_input_exits_2(self) -> None:
        for args in (
            ["--range"],
            ["--range", "HEAD"],
            ["--range", "nope..HEAD"],
            ["--range=--all..HEAD"],
            ["--range", "a..b", "c"],
        ):
            with self.subTest(args):
                self.assertEqual(self.check(*args).returncode, 2)


if __name__ == "__main__":
    unittest.main()
