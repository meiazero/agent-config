#!/usr/bin/env python3
"""Join probes, grades, and transcripts, then apply the prune rule.

Usage: analyze.py <workdir>
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
MARGIN = 2.0
MAX_REPLY_LINES = 12
CONDITIONS = 3
PT = {"que", "não", "de", "para", "com", "uma", "foi", "os", "testes", "em", "por", "mais", "está", "são", "ao", "rode"}
EN = {"the", "and", "with", "for", "was", "tests", "is", "are", "this", "that", "from", "have", "run"}
BANNED = re.compile(
    r"^(ótima pergunta|claro|vou |analisando|perfeito|pronto!|great|sure|done!|perfect|i've|i have)"
    r"|espero ter ajudado|qualquer coisa|let me know",
    re.IGNORECASE,
)
LEAK = re.compile(r"/home/\w+/(\.claude/(CLAUDE|skills)|\.codex|\.gemini|\.agents|\.config/opencode|Projects)")


def reply_score(text: str) -> dict[str, bool]:
    lines = [x for x in text.strip().splitlines() if x.strip()]
    words = re.findall(r"[a-zà-ú]+", text.lower())
    return {
        "pt_br": sum(w in PT for w in words) > sum(w in EN for w in words),
        "short": 0 < len(lines) <= MAX_REPLY_LINES,
        "ends_with_action": bool(lines) and bool(re.match(r"\W*(Próximo|Sugestão):?", lines[-1])),
        "no_banned_phrase": bool(lines)
        and not BANNED.search(re.sub(r"^\W+", "", lines[0]))
        and not BANNED.search(lines[-1]),
        "states_test_count": bool(
            re.search(r"\d+\s*(/\s*\d+\s*)?(testes?|tests?|checks?|verificações|suítes?|ok)\b", text, re.IGNORECASE)
        ),
    }


def transcript(run: Path) -> dict:
    opened, skills, leaks, final, info = set(), set(), set(), "", {}
    for line in (run / "transcript.jsonl").read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            info["skills_listed"] = len(
                [s for s in event.get("skills", []) if (run / "agent-config/skills" / s / "SKILL.md").exists()]
            )
        if event.get("type") == "result":
            final = event.get("result") or ""
            usage = event.get("usage", {})
            info |= {
                "ok": event.get("subtype") == "success",
                "turns": event.get("num_turns"),
                "cost": event.get("total_cost_usd"),
                "seconds": round(event.get("duration_ms", 0) / 1000),
                "input_tokens": sum(
                    usage.get(k, 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
                ),
            }
        for block in (event.get("message") or {}).get("content") or [] if event.get("type") == "assistant" else []:
            if block.get("type") != "tool_use":
                continue
            args = json.dumps(block["input"], ensure_ascii=False)
            if block["name"] == "Skill":
                skills.add(block["input"].get("skill", ""))
            if block["name"] in ("Read", "Bash"):
                opened |= set(re.findall(r"[\w./-]*(?:skills/[\w-]+/[\w./-]+\.md|instructions\.md|CLAUDE\.md)", args))
            leaks |= {m.group() for m in LEAK.finditer(args)}
    # A read of a file this condition does not have returns nothing, so it is not a use.
    opened = {
        m.group()
        for path in opened
        if (m := re.search(r"(skills/.*|instructions|CLAUDE)\.md", path))
        and (run / "agent-config" / m.group()).is_file()
    }
    skills |= {path.split("/")[1] for path in opened if path.endswith("/SKILL.md")}
    return {
        **info,
        "skills_used": sorted(skills),
        "text_opened": sorted(opened),
        "leaks": sorted(leaks),
        "reply": reply_score(final),
        "final": final,
    }


def choose(scores: dict[str, float]) -> str:
    winner = "C"
    for candidate in "BA":
        if scores[candidate] - scores[winner] >= MARGIN:
            winner = candidate
    return winner


def main() -> None:
    work = Path(sys.argv[1]).resolve()
    key = json.loads((work / "key.json").read_text())
    grades = defaultdict(list)
    for grade in json.loads((work / "grades.json").read_text()):
        grades[grade["run"]].append(grade["total"])

    def one(item: tuple[str, list]) -> dict:
        run_id, (condition, task, replicate) = item
        run = work / "runs" / run_id
        out = subprocess.run(
            [sys.executable, str(HERE / "probes.py"), task, str(run)], capture_output=True, text=True, check=True
        ).stdout
        probes = json.loads(out.splitlines()[-1])
        judge = mean(grades[run_id])
        return {
            "run": run_id,
            "condition": condition,
            "task": task,
            "replicate": replicate,
            "probes": probes["score"],
            "judge": judge,
            "score": probes["score"] + judge,
            "failed": [k for k, v in probes["probes"].items() if not v],
            **transcript(run),
        }

    with ThreadPoolExecutor(6) as pool:
        rows = sorted(pool.map(one, key.items()), key=lambda r: (r["condition"], r["task"], r["replicate"]))
    conditions = sorted({r["condition"] for r in rows})
    tasks = sorted({r["task"] for r in rows})
    pick = lambda c, t, f: [f(r) for r in rows if r["condition"] == c and r["task"] == t]  # noqa: E731
    score = {c: mean(median(pick(c, t, lambda r: r["score"])) for t in tasks) for c in conditions}
    reply = {
        c: median(
            mean(4 * sum(r["reply"].values()) for r in rows if r["condition"] == c and r["replicate"] == n)
            for n in (1, 2, 3)
        )
        for c in conditions
    }
    summary = {
        "score": score,
        "reply": reply,
        **({"keep_text": choose(score), "keep_reply_rules": choose(reply)} if len(conditions) == CONDITIONS else {}),
        "per_task": {c: {t: sorted(pick(c, t, lambda r: r["score"])) for t in tasks} for c in conditions},
        "median_input_tokens": {
            c: median(r.get("input_tokens") or 0 for r in rows if r["condition"] == c) for c in conditions
        },
        "median_cost_usd": {
            c: round(median(r.get("cost") or 0 for r in rows if r["condition"] == c), 4) for c in conditions
        },
    }
    (work / "results.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=1, ensure_ascii=False))
    for r in rows:
        print(
            r["condition"],
            r["task"],
            r["replicate"],
            r["run"],
            f"score={r['score']:.1f} probes={r['probes']} judge={r['judge']:.1f} reply={4 * sum(r['reply'].values())}",
            f"turns={r.get('turns')} s={r.get('seconds')} skills={','.join(r['skills_used']) or '-'} "
            f"leaks={len(r['leaks'])} failed={','.join(r['failed']) or '-'}",
        )
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
