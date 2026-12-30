#!/usr/bin/env python3
r"""Lint LaTeX sources for submission rules. Usage: tex_lint.py [--abnt] <file|dir>...

Always: no \resizebox or \scalebox around tables, no vertical rules or \hline in
tables (use booktabs), no hand-written reference list (\bibitem, thebibliography).
ABNT, on with --abnt or when a source loads the UFCdoc class: ufcfigure instead
of figure, and every ufc float has a \caption before its \fonte.
Exit 0: clean. 1: findings. 2: bad input.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MAX_GROUPS = 2
RULES = (
    (r"\\hline\b", r"use \toprule, \midrule, \bottomrule"),
    (r"\\bibitem\b|\\begin\{thebibliography\}", "generate the reference list from a .bib file"),
)
SCALED_TABLE_RE = re.compile(
    r"\\(?:resizebox|scalebox)\b(?:(?!\\end\{|\\input\b|\\includegraphics\b|\n\s*\n).)*?\\begin\{(?:tabular|longtable)",
    re.DOTALL,
)
TABULAR_RE = re.compile(r"\\begin\{(tabular[xy]?\*?|longtable)\}")
FLOAT_RE = re.compile(r"\\begin\{(ufc(?:figure|table|grafico))\}(.*?)\\end\{\1\}", re.DOTALL)


def group_end(text: str, start: int, close: str) -> int:
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "\\":
            continue
        depth += {"{": 1, "}": -1}.get(text[i], 0) if close == "}" else {"[": 1, "]": -1}.get(text[i], 0)
        if depth == 0:
            return i + 1
    return len(text)


def column_spec(text: str, start: int, env: str) -> str:
    groups: list[str] = []
    i = start
    while i < len(text) and text[i] in "{[ \t\n" and len(groups) < MAX_GROUPS:
        if text[i] in " \t\n":
            i += 1
            continue
        end = group_end(text, i, "}" if text[i] == "{" else "]")
        if text[i] == "{":
            groups.append(text[i + 1 : end - 1])
        i = end
        if groups and env in ("tabular", "longtable"):
            break
    return groups[-1] if groups else ""


def lint(path: Path, *, abnt: bool) -> list[str]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"(?<!\\)((?:\\\\)*)%.*", r"\1", raw)
    found = [(m.start(), message) for pattern, message in RULES for m in re.finditer(pattern, text)]
    found += [
        (m.start(), r"\resizebox and \scalebox distort type; trim columns or span table*")
        for m in SCALED_TABLE_RE.finditer(text)
    ]
    for match in TABULAR_RE.finditer(text):
        spec = column_spec(text, match.end(), match.group(1))
        if "\\vrule" in spec or "|" in re.sub(r"[@!><]\{[^}]*\}", "", spec):
            found.append((match.start(), "no vertical rules in tables"))
    if abnt:
        found += [(m.start(), "use ufcfigure, not figure") for m in re.finditer(r"\\begin\{figure\*?\}", text)]
        for match in FLOAT_RE.finditer(text):
            body = match.group(2)
            caption, source = body.find("\\caption"), body.rfind("\\fonte")
            if source < 0:
                found.append((match.start(), f"{match.group(1)} has no \\fonte"))
            elif caption < 0 or caption > source:
                found.append((match.start(), f"{match.group(1)} needs \\caption above \\fonte"))
    return [f"{path}:{text.count(chr(10), 0, pos) + 1}: {message}" for pos, message in sorted(found)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--abnt", action="store_true", help="apply the ABNT rules to every file")
    args = parser.parse_args()
    missing = [str(p) for p in args.paths if not p.exists()]
    files = [f for p in args.paths for f in ([p] if p.is_file() else sorted(p.rglob("*.tex")))]
    if missing or not files:
        parser.error(f"not found: {', '.join(missing)}" if missing else "0 .tex files found")
    abnt = args.abnt or any(
        re.search(r"\\documentclass(\[[^\]]*\])?\{[^}]*UFCdoc\}", f.read_text(encoding="utf-8", errors="replace"))
        for f in files
    )
    findings = [finding for f in files for finding in lint(f, abnt=abnt)]
    print("\n".join(findings) if findings else f"ok: {len(files)} files{' (ABNT)' if abnt else ''}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
