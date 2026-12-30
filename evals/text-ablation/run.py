#!/usr/bin/env python3
"""Build the condition trees and run the replicates.

Usage: run.py <workdir> [--only id,id] [--jobs 6]
"""

from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BASELINE = "57e07db"
TREE = "0e48da2"  # code and pruned skills as they were when the runs started
DOMAIN = (
    "agilespec",
    "babysit-pr",
    "commit",
    "file-pr",
    "leaving-pr-comments",
    "new-project",
    "review-pr",
    "ship",
    "strict-lint",
)
MODEL = "claude-haiku-5-5"
TIMEOUT = 1500
HOME = Path.home()


def sh(*args: str, cwd: Path | None = None) -> str:
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout


def archive(rev: str, dest: Path, *paths: str) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    tar = subprocess.run(["git", "-C", str(ROOT), "archive", rev, *paths], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(dest)], input=tar, check=True)


def build(tree: Path, condition: str) -> None:
    archive(TREE, tree)
    shutil.rmtree(tree / "evals", ignore_errors=True)
    for path in (tree / "skills").rglob("*.md"):
        path.unlink()
    check = tree / "scripts" / "check.sh"
    text = check.read_text()
    text = text.replace("python3 -B skills/humanizer/scripts/validate-package.py\n", "")
    check.write_text(text[: text.index("\nnode --test")] + "\n")
    if condition == "A":
        old = tree.parent / "old"
        archive(BASELINE, old, "skills", "instructions.md")
        keep, source, instructions = None, old / "skills", old / "instructions.md"
    elif condition == "D":  # post hoc: the text that was kept
        keep, source, instructions = None, ROOT / "skills", tree.parent / "final.md"
        text = (ROOT / "instructions.md").read_text()
        instructions.write_text(text.replace("<agent-config>/scripts/check-msg", "skills/commit/scripts/check-msg"))
    else:
        old = tree.parent / "old"
        archive(TREE, old, "skills")
        keep, source, instructions = DOMAIN, old / "skills", HERE / "conditions" / condition / "instructions.md"
    shutil.copy(instructions, tree / "instructions.md")
    (tree / "CLAUDE.md").symlink_to("instructions.md")
    if condition != "C":
        links = tree / ".claude" / "skills"
        links.mkdir(parents=True)
        for skill in sorted(p for p in source.iterdir() if keep is None or p.name in keep):
            for doc in skill.rglob("*.md"):
                dest = tree / "skills" / doc.relative_to(source)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(doc, dest)
            (links / skill.name).symlink_to(Path("../../skills") / skill.name)
    shutil.rmtree(tree.parent / "old", ignore_errors=True)


def init(tree: Path) -> None:
    sh("git", "init", "-q", "-b", "work", cwd=tree)
    for key, value in (("user.name", "Dev"), ("user.email", "dev@example.com"), ("commit.gpgsign", "false")):
        sh("git", "config", key, value, cwd=tree)
    sh("git", "add", "-A", "-f", cwd=tree)
    sh("git", "commit", "-qm", "chore: import the project", cwd=tree)
    sh("git", "tag", "base", cwd=tree)


def sandbox(run: Path) -> list[str]:
    args = [
        "bwrap",
        "--ro-bind",
        "/",
        "/",
        "--dev",
        "/dev",
        "--proc",
        "/proc",
        "--tmpfs",
        "/tmp",  # noqa: S108 (a mount point inside the sandbox)
        "--tmpfs",
        str(HOME / "Projects"),
    ]
    for hidden in (
        ".claude/skills",
        ".claude/projects",
        ".claude/hooks",
        ".codex",
        ".gemini",
        ".agents",
        ".config/opencode",
        ".agent-config-backup",
    ):
        if (HOME / hidden).is_dir():
            args += ["--tmpfs", str(HOME / hidden)] if hidden != ".claude/skills" else []
    args += [
        "--bind",
        str(HOME / ".claude"),
        str(HOME / ".claude"),
        "--tmpfs",
        str(HOME / ".claude/skills"),
        "--tmpfs",
        str(HOME / ".claude/projects"),
        "--bind",
        str(HOME / ".cache"),
        str(HOME / ".cache"),
    ]
    if (HOME / ".claude.json").exists():
        args += ["--bind", str(HOME / ".claude.json"), str(HOME / ".claude.json")]
    return [
        *args,
        "--bind",
        str(run),
        str(run),
        "--chdir",
        str(run / "agent-config"),
        "--unshare-pid",
        "--die-with-parent",
    ]


def execute(run: Path, task: str) -> str:
    env = {k: os.environ[k] for k in ("HOME", "PATH", "LANG", "USER", "TERM") if k in os.environ}
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    command = [
        "claude",
        "-p",
        json.loads((HERE / "tasks.json").read_text())[task],
        "--model",
        MODEL,
        "--setting-sources",
        "project",
        "--strict-mcp-config",
        "--no-session-persistence",
        "--dangerously-skip-permissions",
        "--output-format",
        "stream-json",
        "--verbose",
    ]
    with (
        (run / "transcript.jsonl").open("w", encoding="utf-8") as out,
        (run / "stderr.txt").open("w", encoding="utf-8") as err,
    ):
        try:
            code = subprocess.run(
                [*sandbox(run), *command],
                stdin=subprocess.DEVNULL,
                stdout=out,
                stderr=err,
                env=env,
                timeout=TIMEOUT,
                check=False,
            ).returncode
        except subprocess.TimeoutExpired:
            code = -1
    return f"{run.name} exit={code}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workdir", type=Path)
    parser.add_argument("--only", default="", help="rerun these run ids")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--conditions", default="ABC", help="D is the text that was kept")
    parser.add_argument("--build-only", action="store_true")
    args = parser.parse_args()
    work = args.workdir.resolve()
    key_file = work / "key.json"
    if not key_file.exists():
        cells = [(c, t, r) for c in args.conditions for t in ("range", "agent") for r in (1, 2, 3)]
        random.SystemRandom().shuffle(cells)
        work.mkdir(parents=True, exist_ok=True)
        key_file.write_text(json.dumps({f"r{i:02}": cell for i, cell in enumerate(cells)}, indent=1))
    key = json.loads(key_file.read_text())
    todo = args.only.split(",") if args.only else [k for k in key if not (work / "runs" / k).exists()]
    for run_id in todo:
        run = work / "runs" / run_id
        shutil.rmtree(run, ignore_errors=True)
        build(run / "agent-config", key[run_id][0])
        init(run / "agent-config")
    if args.build_only:
        return
    with ThreadPoolExecutor(args.jobs) as pool:
        for line in pool.map(lambda k: execute(work / "runs" / k, key[k][1]), todo):
            print(line, flush=True)


if __name__ == "__main__":
    main()
