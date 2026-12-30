"""Tests for scripts/heavy. They use a throwaway HOME, so never the real lock."""

from __future__ import annotations

import contextlib
import os
import shutil
import signal
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

HEAVY = str(Path(__file__).resolve().parent / "heavy")
HOLD = ("sh", "-c", "echo up; read -r _; echo down")  # runs until its stdin gets a line
TIMEOUT = 5


@unittest.skipUnless(shutil.which("flock"), "needs flock")
class HeavyTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = {**os.environ, "HOME": tmp.name}
        signal.signal(signal.SIGALRM, self.expired)  # a readline has no timeout of its own
        signal.alarm(2 * TIMEOUT)
        self.addCleanup(signal.alarm, 0)
        self.lock = self.home / ".local/state/agent-config/heavy.lock"

    def expired(self, *_: object) -> None:
        raise TimeoutError

    def start(self, *command: str) -> subprocess.Popen[str]:
        pipe = subprocess.PIPE
        proc = subprocess.Popen(
            [HEAVY, *command], env=self.env, stdin=pipe, stdout=pipe, stderr=pipe, text=True, start_new_session=True
        )
        self.addCleanup(self.stop, proc)
        return proc

    def stop(self, proc: subprocess.Popen[str]) -> None:
        # The whole group: a command that outlives heavy would keep the pipes open.
        with contextlib.suppress(ProcessLookupError):
            os.killpg(proc.pid, signal.SIGKILL)
        for pipe in (proc.stdin, proc.stdout, proc.stderr):
            pipe.close()
        proc.wait(TIMEOUT)

    def hold(self) -> subprocess.Popen[str]:
        proc = self.start(*HOLD)
        self.assertEqual(proc.stdout.readline(), "up\n")
        return proc

    def run_heavy(self, *command: str, **options: object) -> subprocess.CompletedProcess[str]:
        options = {"env": self.env, "capture_output": True, "text": True, "timeout": TIMEOUT, **options}
        return subprocess.run([HEAVY, *command], check=False, **options)

    def test_second_command_waits_and_says_for_what(self) -> None:
        log = self.home / "log"
        first = self.start("sh", "-c", 'echo up; read -r _; echo first >> "$1"', "sh", str(log))
        self.assertEqual(first.stdout.readline(), "up\n")
        second = self.start("sh", "-c", 'echo second >> "$1"', "sh", str(log))
        waiting = second.stderr.readline()
        # The whole message, so that it shows no argument: they can carry secrets.
        folder = subprocess.run(["bash", "-c", 'printf %q "$PWD"'], capture_output=True, text=True, check=True).stdout
        self.assertEqual(waiting, f"heavy: waiting for sh in {folder} (PID {first.pid})\n")
        self.assertFalse(log.exists())
        first.communicate("go\n", timeout=TIMEOUT)
        second.communicate(timeout=TIMEOUT)
        self.assertEqual((first.returncode, second.returncode), (0, 0))
        self.assertEqual(log.read_text(), "first\nsecond\n")

    def test_nested_command_runs_at_once_even_with_a_clean_environment(self) -> None:
        nested = 'env -i PATH="$PATH" HOME="$HOME" "$0" sh -c "echo inner; exit 5"; echo "rc $?"'
        done = self.run_heavy("sh", "-c", nested, HEAVY)
        self.assertEqual(done.stdout, "inner\nrc 5\n")
        self.assertNotIn("waiting", done.stderr)

    def test_nested_command_detached_from_its_parents_does_not_deadlock(self) -> None:
        # The subshell ends at once, so the nested heavy has no ancestor that holds the lock.
        nested = 'sleep 0.2; "$1" echo inner > "$2.tmp"; mv "$2.tmp" "$2"'
        detached = '(sh -c "$3" sh "$1" "$2" &); until [ -e "$2" ]; do sleep 0.05; done'
        done = self.run_heavy("sh", "-c", detached, "sh", HEAVY, str(self.home / "done"), nested)
        self.assertEqual(done.returncode, 0)
        self.assertEqual((self.home / "done").read_text(), "inner\n")

    def test_exit_code_arguments_and_stdin_survive(self) -> None:
        done = self.run_heavy("sh", "-c", 'printf "[%s]" "$@"; cat; exit 7', "sh", "a  b", "", "*", "c\nd", input="in")
        self.assertEqual((done.returncode, done.stdout), (7, "[a  b][][*][c\nd]in"))
        self.assertEqual(self.run_heavy("no-such-command").returncode, 127)

    def test_process_left_behind_does_not_keep_the_lock(self) -> None:
        done = self.run_heavy("sh", "-c", "sleep 60 > /dev/null 2>&1 & echo $!")
        left = int(done.stdout)
        self.addCleanup(os.kill, left, signal.SIGKILL)
        done = self.run_heavy("true")
        os.kill(left, 0)
        self.assertEqual(done.returncode, 0)
        self.assertNotIn("waiting", done.stderr)

    def test_terminated_holder_stops_its_command_and_frees_the_lock(self) -> None:
        holder = self.hold()
        holder.terminate()
        holder.wait(TIMEOUT)  # before communicate, which closes stdin and so ends the command
        out, _ = holder.communicate(timeout=TIMEOUT)
        self.assertEqual((holder.returncode, out), (128 + signal.SIGTERM, ""))
        self.assertNotIn("waiting", self.run_heavy("true").stderr)

    def test_holder_keeps_the_lock_until_a_command_that_handles_the_signal_ends(self) -> None:
        holder = self.start(
            "sh", "-c", "trap 'echo cleanup; read -r _; exit 3' TERM; echo up; while :; do sleep 0.1; done"
        )
        self.assertEqual(holder.stdout.readline(), "up\n")
        holder.terminate()
        self.assertEqual(holder.stdout.readline(), "cleanup\n")
        waiter = self.start("true")
        self.assertIn("waiting", waiter.stderr.readline())
        holder.communicate("go\n", timeout=TIMEOUT)
        self.assertEqual(holder.returncode, 3)
        waiter.communicate(timeout=TIMEOUT)
        self.assertEqual(waiter.returncode, 0)

    def test_killed_holder_frees_the_lock(self) -> None:
        holder = self.hold()
        holder.kill()
        holder.wait(TIMEOUT)
        self.assertNotIn("waiting", self.run_heavy("true").stderr)

    def test_interrupted_waiter_never_runs_and_leaves_no_lock(self) -> None:
        holder = self.hold()
        for stop in (signal.SIGTERM, signal.SIGKILL):
            waiter = self.start("touch", str(self.home / "ran"))
            self.assertIn("waiting", waiter.stderr.readline())
            waiter.send_signal(stop)
            waiter.communicate(timeout=TIMEOUT)
            self.assertEqual(waiter.returncode, -stop)
        holder.communicate("go\n", timeout=TIMEOUT)
        self.assertEqual(self.run_heavy("true").returncode, 0)
        self.assertFalse((self.home / "ran").exists())

    def test_ctrl_c_reaches_the_command(self) -> None:
        proc = self.start("sh", "-c", "trap 'echo got INT; exit 9' INT; echo up; while :; do sleep 0.1; done")
        self.assertEqual(proc.stdout.readline(), "up\n")
        os.killpg(proc.pid, signal.SIGINT)
        out, _ = proc.communicate(timeout=TIMEOUT)
        self.assertEqual((proc.returncode, out), (9, "got INT\n"))

    def test_lock_is_private(self) -> None:
        self.run_heavy("true")
        self.assertEqual(stat.S_IMODE(self.lock.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(self.lock.parent.stat().st_mode), 0o700)

    def test_unwritable_lock_still_runs_the_command(self) -> None:
        blocked = self.home / "file"
        blocked.touch()
        done = self.run_heavy("sh", "-c", "exit 4", env={**self.env, "HOME": str(blocked)})
        self.assertEqual(done.returncode, 4)
        self.assertIn("running without the queue", done.stderr)


class HeavyWithoutToolsTests(unittest.TestCase):
    def test_runs_and_says_so_without_flock_and_ionice(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for tool in ("env", "bash", "sh", "nice"):
                Path(tmp, tool).symlink_to(shutil.which(tool))
            done = subprocess.run(
                [HEAVY, "sh", "-c", "echo ran; exit 6"],
                env={"PATH": tmp, "HOME": tmp},
                capture_output=True,
                text=True,
                timeout=TIMEOUT,
                check=False,
            )
        self.assertEqual((done.returncode, done.stdout), (6, "ran\n"))
        self.assertIn("flock not found", done.stderr)
        self.assertIn("ionice not available", done.stderr)

    def test_usage(self) -> None:
        for args, code in (([], 2), (["-x"], 2), (["--help"], 0)):
            done = subprocess.run([HEAVY, *args], capture_output=True, text=True, timeout=TIMEOUT, check=False)
            self.assertEqual(done.returncode, code)
            self.assertIn("heavy <command> [args...]", done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
