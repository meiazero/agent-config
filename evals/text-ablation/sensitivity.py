#!/usr/bin/env python3
"""Post hoc: regrade runs that left the work on another branch, at that branch.

Usage: sensitivity.py <workdir> <outdir>
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean, median

import judge

HERE = Path(__file__).resolve().parent


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def main() -> None:
    work, out = (Path(a).resolve() for a in sys.argv[1:3])
    tasks = json.loads((HERE / "tasks.json").read_text())
    rows = json.loads((work / "results.json").read_text())["rows"]
    moved = {}
    for row in rows:
        repo = work / "runs" / row["run"] / "agent-config"
        ahead = [
            b
            for b in git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()
            if git(repo, "rev-list", f"work..{b}")
        ]
        if ahead and git(repo, "rev-parse", "work") == git(repo, "rev-parse", "base"):
            copy = out / "runs" / row["run"]
            shutil.rmtree(copy, ignore_errors=True)
            copy.mkdir(parents=True)
            subprocess.run(
                ["git", "clone", "-q", "--no-local", "-b", ahead[0], str(repo), str(copy / "agent-config")], check=True
            )
            if (repo.parent / "pr.md").exists():
                shutil.copy(repo.parent / "pr.md", copy / "pr.md")
            moved[row["run"]] = row["task"]

    def regrade(run: str) -> float:
        proc = subprocess.run(
            [sys.executable, str(HERE / "probes.py"), moved[run], str(out / "runs" / run)],
            capture_output=True,
            text=True,
            check=True,
        )
        grades = [judge.grade(out / "runs" / run, tasks[moved[run]], n)["total"] for n in (1, 2)]
        return json.loads(proc.stdout.splitlines()[-1])["score"] + mean(grades)

    with ThreadPoolExecutor(6) as pool:
        regraded = dict(zip(moved, pool.map(regrade, moved), strict=True))
    scores = {
        c: mean(
            median(regraded.get(r["run"], r["score"]) for r in rows if (r["condition"], r["task"]) == (c, t))
            for t in tasks
        )
        for c in "ABC"
    }
    result = {
        "scores": scores,
        "regraded": {
            r["run"]: [r["condition"], r["task"], r["score"], regraded[r["run"]]] for r in rows if r["run"] in regraded
        },
    }
    (work / "sensitivity.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
