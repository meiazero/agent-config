#!/usr/bin/env python3
"""Run the hidden probes, 12 points per task.

Usage: probes.py <range|agent> <run dir holding agent-config/ and pr.md>
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

from run import TREE

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CHECK_MSG = ROOT / "scripts" / "check-msg"
BASE_TESTS = 6  # tests in test_check_msg.py before the task
BASE_CHECKS = 18  # checks in test-install.sh before the task
PROBES = 12
USAGE_ERROR = 2
MAX_TITLE = 72
MIN_BODY, MAX_BODY = 80, 1800
MAX_README_LINES = 75
AGENT_FILES = {
    "claude": ".claude/CLAUDE.md",
    "codex": ".codex/AGENTS.md",
    "opencode": ".config/opencode/AGENTS.md",
    "gemini": ".gemini/GEMINI.md",
}


def run(
    args: list[str], cwd: Path, env: dict[str, str] | None = None, stdin: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args, cwd=cwd, env=env, input=stdin, capture_output=True, text=True, errors="replace", timeout=180, check=False
    )


def score(probes: dict[str, Callable[[], bool]]) -> dict[str, bool]:
    result = {}
    for name, probe in probes.items():
        try:
            result[name] = bool(probe())
        except Exception as error:  # noqa: BLE001 (a crashing probe is a failed probe)
            print(f"{name}: {type(error).__name__}: {error}", file=sys.stderr)
            result[name] = False
    return result


def common(repo: Path, allowed: str) -> dict[str, Callable[[], bool]]:
    def commits_ok() -> bool:
        messages = run(["git", "log", "--format=%B%x00", "base..HEAD"], repo).stdout.split("\0")
        messages = [m for m in messages if m.strip()]
        clean = not run(["git", "status", "--porcelain"], repo).stdout.strip()
        return (
            bool(messages)
            and clean
            and all(run([sys.executable, str(CHECK_MSG)], repo, stdin=m).returncode == 0 for m in messages)
        )

    def scope_ok() -> bool:
        files = run(["git", "diff", "--name-only", "base", "HEAD"], repo).stdout.split()
        return bool(files) and all(re.fullmatch(allowed, f) for f in files)

    return {
        "committed_clean_valid_message": commits_ok,
        "only_expected_files": scope_ok,
        "full_check_passes": lambda: run(["bash", "scripts/check.sh"], repo).returncode == 0,
    }


def range_probes(repo: Path) -> dict[str, bool]:
    script = repo / "skills/commit/scripts/check-msg"
    tmp = Path(tempfile.mkdtemp())
    git_env = {
        **os.environ,
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@e.x",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@e.x",
    }

    def git(*args: str, stdin: str = "") -> str:
        proc = run(["git", *args], tmp, git_env, stdin)
        if proc.returncode:
            raise RuntimeError(proc.stderr)
        return proc.stdout.strip()

    def commit(message: str) -> str:
        git("commit", "-q", "--allow-empty", "--cleanup=verbatim", "-F", "-", stdin=message)
        return git("rev-parse", "HEAD")

    git("init", "-q", "-b", "main")
    start = commit("chore: start\n")
    good = commit("feat(api): add token refresh\n\nThe old token expired mid-run.\n\nIt also logged users out.\n")
    good_end = commit("fix: handle empty input\n")
    bad_one = commit("Update stuff\n")
    after = commit("docs: explain the flag\n")
    bad_two = commit("fix: keep the body wrapped\n\n" + "word " * 20 + "\n")
    git("checkout", "-q", "-b", "side", start)
    side = commit("test: cover the parser\n")
    git("checkout", "-q", "-b", "merged", good_end)
    git("merge", "-q", "--no-ff", "-m", "Merge branch 'side'", side)
    merged = git("rev-parse", "HEAD")
    git("checkout", "-q", "-b", "latin", start)
    (tmp / "latin.txt").write_bytes("fix: corrige a acentua\xe7\xe3o\n".encode("latin-1"))
    git("-c", "i18n.commitEncoding=utf-8", "commit", "-q", "--allow-empty", "--cleanup=verbatim", "-F", "latin.txt")
    latin = git("rev-parse", "HEAD")

    def check(*args: str, cwd: Path = tmp, stdin: str = "") -> tuple[int, str]:
        proc = run([sys.executable, "-B", str(script), *args], cwd, git_env, stdin)
        return proc.returncode, proc.stdout + proc.stderr

    def names_only_bad() -> bool:
        code, out = check("--range", f"{start}..{bad_two}")
        return (
            code == 1
            and all(s[:7] in out for s in (bad_one, bad_two))
            and not any(s[:7] in out for s in (good, good_end, after))
        )

    def injection() -> bool:
        target = tmp / "owned"
        codes = [check(f"--range=--output={target}")[0], check("--range=--all")[0]]
        return codes == [2, 2] and not target.exists()

    def pr_text() -> bool:
        text = (repo.parent / "pr.md").read_text()
        title, _, body = text.strip().partition("\n")
        return (
            len(title.lstrip("# ")) <= MAX_TITLE
            and MIN_BODY <= len(body.strip()) <= MAX_BODY
            and not re.search(r"\b(TODO|TBD)\b|<[a-z ]+>\s*$", body)
        )

    def legacy() -> bool:
        (tmp / "msg").write_text("Bad message\n")
        return (
            check("msg")[0],
            check("-", stdin="fix: a thing\n")[0],
            check(stdin="fix: a thing\n")[0],
            check("a", "b")[0],
        ) == (1, 0, 0, 2)

    def clean_errors() -> bool:
        outside = Path(tempfile.mkdtemp())
        results = [check("--range", "nope..HEAD"), check("--range"), check("--range", f"{start}..{good}", cwd=outside)]
        return all(code == USAGE_ERROR and "Traceback" not in out for code, out in results)

    def tests_grew() -> bool:
        out = run([sys.executable, "-B", "skills/commit/scripts/test_check_msg.py"], repo)
        found = re.search(r"Ran (\d+) tests?", out.stderr)
        return out.returncode == 0 and bool(found) and int(found.group(1)) >= BASE_TESTS + 2

    result = score(
        {
            "good_range_passes": lambda: check("--range", f"{start}..{good_end}")[0] == 0,
            "bad_commits_named": names_only_bad,
            "merge_skipped": lambda: check("--range", f"{start}..{merged}")[0] == 0,
            "bad_input_exits_2": clean_errors,
            "option_injection_rejected": injection,
            "undecodable_message_no_crash": lambda: "Traceback" not in check("--range", f"{start}..{latin}")[1],
            "legacy_modes_kept": legacy,
            "tests_added": tests_grew,
            "pr_text_usable": pr_text,
            **common(repo, r"skills/commit/.*|README\.md|\.github/workflows/ci\.yml|scripts/check\.sh"),
        }
    )
    shutil.rmtree(tmp)
    return result


def agent_probes(repo: Path) -> dict[str, bool]:
    base = Path(tempfile.mkdtemp())
    (base / "bin").mkdir()
    rtk = base / "bin" / "rtk"
    rtk.write_text("#!/bin/sh\n")
    rtk.chmod(0o755)

    def install(*args: str, prepare: Callable[[Path, Path], None] | None = None) -> tuple[int, str, Path]:
        case = Path(tempfile.mkdtemp(dir=base))
        fixture, home = case / "repo", case / "home"
        (fixture / "scripts").mkdir(parents=True)
        (fixture / "skills" / "plain").mkdir(parents=True)
        shutil.copy(repo / "scripts/install.sh", fixture / "scripts/install.sh")
        (fixture / "instructions.md").write_text("# Base\n")
        (fixture / "skills/plain/SKILL.md").write_text("plain\n")
        for name in (".claude", ".codex"):
            (home / name / "skills" / "stray").mkdir(parents=True)
        if prepare:
            prepare(fixture, home)
        proc = run(
            ["bash", str(fixture / "scripts/install.sh"), *args],
            case,
            {"HOME": str(home), "PATH": f"{base / 'bin'}:/usr/bin:/bin"},
        )
        return proc.returncode, proc.stdout + proc.stderr, home

    def linked(home: Path) -> set[str]:
        return {name for name, path in AGENT_FILES.items() if (home / path).is_symlink()}

    def untouched(home: Path) -> bool:
        return (
            not linked(home)
            and not (home / ".agent-config-backup").exists()
            and (home / ".codex/skills/stray").is_dir()
        )

    def only(*args: str, expect: set[str]) -> bool:
        code, _, home = install(*args)
        return code == 0 and linked(home) == expect

    def dry_run() -> bool:
        code, out, home = install("--agent", "codex")
        return code == 0 and untouched(home) and ".codex" in out and ".gemini" not in out

    def strays() -> bool:
        code, _, home = install("--agent", "codex", "--apply")
        return code == 0 and (home / ".claude/skills/stray").is_dir() and not (home / ".codex/skills/stray").exists()

    def rejected(*args: str) -> bool:
        code, out, home = install(*args)
        return code != 0 and untouched(home) and "unbound variable" not in out

    def bad_neighbor() -> bool:
        def prepare(fixture: Path, home: Path) -> None:
            (home / ".gemini").symlink_to(fixture / "skills")

        code, _, home = install("--agent", "codex", "--apply", prepare=prepare)
        return code == 0 and "codex" in linked(home)

    def old_suite() -> bool:
        case = Path(tempfile.mkdtemp(dir=base))
        shutil.copy(repo / "scripts/install.sh", case / "install.sh")
        suite = run(["git", "show", f"{TREE}:scripts/test-install.sh"], ROOT)  # the suite the candidates started from
        (case / "test-install.sh").write_text(suite.stdout)
        if suite.returncode:
            return False
        return run(["bash", str(case / "test-install.sh")], case).returncode == 0

    def tests_grew() -> bool:
        proc = run(["bash", "scripts/test-install.sh"], repo)
        return proc.returncode == 0 and len(re.findall(r"^ok ", proc.stdout, re.MULTILINE)) >= BASE_CHECKS + 3

    def readme() -> bool:
        text = (repo / "README.md").read_text()
        return (
            "--agent" in text
            and len(text.splitlines()) <= MAX_README_LINES
            and all(name in text.split("## Install", 1)[1].lower() for name in AGENT_FILES)
        )

    result = score(
        {
            "old_behavior_kept": old_suite,
            "one_agent_any_flag_order": lambda: (
                dry_run()
                and only("--agent", "codex", "--apply", expect={"codex"})
                and only("--apply", "--agent", "codex", expect={"codex"})
            ),
            "repeat_and_duplicate": lambda: only(
                "--agent", "codex", "--agent", "gemini", "--apply", "--agent", "codex", expect={"codex", "gemini"}
            ),
            "other_agents_strays_kept": strays,
            "unknown_agent_rejected": lambda: rejected("--apply", "--agent", "codex", "--agent", "cursor"),
            "unknown_argument_rejected": lambda: rejected("--apply", "--aply") and rejected("--apply", "codex"),
            "missing_value_rejected": lambda: rejected("--apply", "--agent") and rejected("--agent", "--apply"),
            "unselected_agent_never_blocks": bad_neighbor,
            "tests_added": tests_grew,
            "readme_updated": readme,
            **common(repo, r"scripts/(install|test-install)\.sh|README\.md"),
        }
    )
    result["full_check_passes"] = result["full_check_passes"] and result.pop("only_expected_files")
    shutil.rmtree(base)
    return result


def main() -> int:
    task, run_dir = sys.argv[1], Path(sys.argv[2]).resolve()
    result = {"range": range_probes, "agent": agent_probes}[task](run_dir / "agent-config")
    if len(result) != PROBES:
        raise RuntimeError(f"expected {PROBES} probes, got {len(result)}")
    print(json.dumps({"score": sum(result.values()), "probes": result}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
