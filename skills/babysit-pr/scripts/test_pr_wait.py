"""Regression tests for gating-bot tracking in pr-wait."""

from __future__ import annotations

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import ModuleType
from unittest import mock

SCRIPT = Path(__file__).resolve().with_name("pr-wait")


def load_pr_wait() -> ModuleType:
    prev = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        loader = importlib.machinery.SourceFileLoader("pr_wait_mod", str(SCRIPT))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        assert spec is not None
        module = importlib.util.module_from_spec(spec)
        loader.exec_module(module)
        return module
    finally:
        sys.dont_write_bytecode = prev


pr_wait = load_pr_wait()


def make_pr(head: str, comments: list[dict] | None = None, reviews: list[dict] | None = None) -> dict:
    return {
        "url": "https://github.com/owner/repo/pull/7",
        "state": "OPEN",
        "headRefOid": head,
        "baseRefName": "main",
        "mergeStateStatus": "CLEAN",
        "author": {"login": "alice"},
        "viewer": "alice",
        "baseRef": {"target": {"oid": "0000000aaaa"}},
        "comments": {"nodes": comments or []},
        "reviews": {"nodes": reviews or []},
        "reviewThreads": {"nodes": []},
    }


def ci_pass() -> dict[str, dict]:
    return {"ci": {"name": "ci", "bucket": "pass", "link": "https://example.com/ci", "description": ""}}


class GatingBotsReadyTest(unittest.TestCase):
    def _watcher(self, state_dir: Path) -> object:
        w = pr_wait.Watcher("owner/repo", 7, "ready", 5)
        w.required = set()
        w.behind = lambda *_args: ""
        return w

    def _poll_twice_capture_exit(self, watcher: object, pr_data: dict, checks: dict[str, dict]) -> int | None:
        watcher.fetch_pr = lambda: pr_data
        watcher.fetch_checks = lambda: checks
        for _ in range(2):
            try:
                watcher.poll()
            except SystemExit as exc:
                return int(exc.code)
        return None

    def test_retries_required_check_discovery_before_allowing_ready(self) -> None:
        for failed_source in ("rules/branches/main", "branches/main/protection/required_status_checks"):
            with self.subTest(source=failed_source), tempfile.TemporaryDirectory() as tmp:
                with mock.patch.object(pr_wait, "STATE_DIR", Path(tmp)):
                    watcher = self._watcher(Path(tmp))
                    watcher.required = None
                    watcher.fetch_pr = lambda: make_pr("1234567abcdef")
                    checks = ci_pass()
                    watcher.fetch_checks = mock.Mock(return_value=checks)
                    failure = pr_wait.GhError("HTTP 503: Service Unavailable", transient=True)
                    failed = False

                    def discover(args: list[str]) -> list[str]:
                        nonlocal failed
                        if args[1].endswith(failed_source) and not failed:
                            failed = True
                            raise failure
                        return ["required-build"] if "/rules/" in args[1] else []

                    with mock.patch.object(pr_wait, "gh_lines", side_effect=discover):
                        with self.assertRaises(pr_wait.GhError):
                            watcher.poll()
                        self.assertIsNone(watcher.required)
                        watcher.fetch_checks.assert_not_called()

                        for _ in range(2):
                            watcher.poll()
                        self.assertEqual(watcher.required, {"required-build"})

                        checks["required-build"] = {**checks["ci"], "name": "required-build"}
                        self.assertEqual(
                            self._poll_twice_capture_exit(watcher, make_pr("1234567abcdef"), checks), 0
                        )

    def test_waits_until_all_detected_gating_bots_finish(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            with mock.patch.object(pr_wait, "STATE_DIR", state_dir):
                watcher = self._watcher(state_dir)
                head = "1111111abcdef"
                pr_data = make_pr(head)
                checks = {
                    **ci_pass(),
                    "macroscope": {"name": "macroscope", "bucket": "pass", "link": "", "description": ""},
                    "greptile": {"name": "greptile", "bucket": "pending", "link": "", "description": ""},
                }
                code = self._poll_twice_capture_exit(watcher, pr_data, checks)
                self.assertIsNone(code, "ready exited before pending greptile finished")

                checks["greptile"]["bucket"] = "pass"
                code = self._poll_twice_capture_exit(watcher, pr_data, checks)
                self.assertEqual(code, 0)

    def test_persists_check_only_gating_bot_across_new_head_and_restart(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            with mock.patch.object(pr_wait, "STATE_DIR", state_dir):
                first_head = "aaaaaaa111111"
                second_head = "bbbbbbb222222"

                w1 = self._watcher(state_dir)
                checks_head1 = {
                    **ci_pass(),
                    "greptile": {"name": "greptile", "bucket": "pending", "link": "", "description": ""},
                }
                self.assertIsNone(self._poll_twice_capture_exit(w1, make_pr(first_head), checks_head1))
                w1.save()

                # Restart watcher on the new head before greptile registers its check.
                w2 = self._watcher(state_dir)
                code = self._poll_twice_capture_exit(w2, make_pr(second_head), ci_pass())
                self.assertIsNone(code, "ready exited on new head without waiting for previously seen greptile")

                checks_head2_done = {
                    **ci_pass(),
                    "greptile": {"name": "greptile", "bucket": "pass", "link": "", "description": ""},
                }
                code = self._poll_twice_capture_exit(w2, make_pr(second_head), checks_head2_done)
                self.assertEqual(code, 0)

    def test_ready_without_any_gating_bot_still_exits_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            with mock.patch.object(pr_wait, "STATE_DIR", state_dir):
                watcher = self._watcher(state_dir)
                code = self._poll_twice_capture_exit(watcher, make_pr("ccccccc333333"), ci_pass())
                self.assertEqual(code, 0)

    def test_loads_existing_state_file_without_gating_bots_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            state_file = state_dir / "owner__repo__7.json"
            state_file.write_text(
                json.dumps(
                    {
                        "reported": ["bot:greptile:aaaaaaa111111"],
                        "summaries": {},
                        "base_oid": None,
                        "merge_state": None,
                    }
                )
            )
            with mock.patch.object(pr_wait, "STATE_DIR", state_dir):
                watcher = self._watcher(state_dir)
                self.assertEqual(watcher.gating_bots, set())
                code = self._poll_twice_capture_exit(watcher, make_pr("ddddddd444444"), ci_pass())
                self.assertEqual(code, 0)

    def test_same_head_remembers_verified_completion_unless_pending_check_returns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            with mock.patch.object(pr_wait, "STATE_DIR", state_dir):
                head = "9999999abcdef"
                w1 = self._watcher(state_dir)
                checks_done = {
                    **ci_pass(),
                    "greptile": {"name": "greptile", "bucket": "pass", "link": "", "description": ""},
                }
                self.assertEqual(self._poll_twice_capture_exit(w1, make_pr(head), checks_done), 0)

                # Restart on the same head with greptile omitted from checks: prior verified completion holds.
                w2 = self._watcher(state_dir)
                self.assertEqual(self._poll_twice_capture_exit(w2, make_pr(head), ci_pass()), 0)

                # If a pending greptile check reappears on the same head, it takes precedence.
                w3 = self._watcher(state_dir)
                checks_pending = {
                    **ci_pass(),
                    "greptile": {"name": "greptile", "bucket": "pending", "link": "", "description": ""},
                }
                self.assertIsNone(self._poll_twice_capture_exit(w3, make_pr(head), checks_pending))

    def test_malformed_gating_bots_values_are_ignored(self) -> None:
        for bad_value in (None, 42, True, {"greptile": False}, "greptile"):
            with self.subTest(bad_value=bad_value), tempfile.TemporaryDirectory() as tmp:
                state_dir = Path(tmp)
                state_file = state_dir / "owner__repo__7.json"
                state_file.write_text(
                    json.dumps(
                        {
                            "reported": [],
                            "summaries": {},
                            "gating_bots": bad_value,
                            "base_oid": None,
                            "merge_state": None,
                        }
                    )
                )
                with mock.patch.object(pr_wait, "STATE_DIR", state_dir):
                    watcher = self._watcher(state_dir)
                    self.assertEqual(watcher.gating_bots, set())
                    code = self._poll_twice_capture_exit(watcher, make_pr("eeeeeee555555"), ci_pass())
                    self.assertEqual(code, 0)

    def test_stale_state_resets_events_but_preserves_gating_bots(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            state_file = state_dir / "owner__repo__7.json"
            state_file.write_text(
                json.dumps(
                    {
                        "reported": ["c:old-comment"],
                        "summaries": {},
                        "gating_bots": ["greptile"],
                        "base_oid": None,
                        "merge_state": None,
                    }
                )
            )
            stale_time = time.time() - pr_wait.STALE_STATE_SECONDS - 60
            os.utime(state_file, (stale_time, stale_time))
            with mock.patch.object(pr_wait, "STATE_DIR", state_dir):
                watcher = self._watcher(state_dir)
                self.assertTrue(watcher.baseline)
                self.assertEqual(watcher.reported, set())
                self.assertEqual(watcher.gating_bots, {"greptile"})
                code = self._poll_twice_capture_exit(watcher, make_pr("fffffff666666"), ci_pass())
                self.assertIsNone(code, "ready exited after stale reset without waiting for greptile")

    def test_human_activity_with_bot_substring_emits_events_and_does_not_register_bot(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            state_file = state_dir / "owner__repo__7.json"
            state_file.write_text(
                json.dumps({"reported": [], "summaries": {}, "gating_bots": [], "base_oid": None, "merge_state": None})
            )
            with mock.patch.object(pr_wait, "STATE_DIR", state_dir):
                human_comment = {
                    "id": "c1",
                    "url": "https://github.com/owner/repo/pull/7#issuecomment-1",
                    "body": "looks good",
                    "author": {"login": "greptile-fan", "__typename": "User"},
                }
                human_review = {
                    "id": "r1",
                    "url": "https://github.com/owner/repo/pull/7#pullrequestreview-1",
                    "state": "APPROVED",
                    "body": "ship it",
                    "commit": {"oid": "1234567abcdef"},
                    "author": {"login": "greptile-fan", "__typename": "User"},
                }
                w1 = self._watcher(state_dir)
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    code = self._poll_twice_capture_exit(
                        w1,
                        make_pr("1234567abcdef", comments=[human_comment], reviews=[human_review]),
                        ci_pass(),
                    )
                self.assertEqual(code, 0)
                self.assertEqual(w1.gating_bots, set())
                printed = out.getvalue()
                self.assertIn("comment from greptile-fan: looks good", printed)
                self.assertIn("review from greptile-fan (approved): ship it", printed)


if __name__ == "__main__":
    unittest.main()
