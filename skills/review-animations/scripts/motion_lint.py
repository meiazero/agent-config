#!/usr/bin/env python3
"""Lint motion and touch code. Usage: motion_lint.py <file|dir>...

Reports `path:line: rule: fix` for patterns that are wrong wherever they appear:
transition: all, scale(0) entrances, ease-in, disabled zoom, user-select: none on
the page, :hover motion outside a hover media query (CSS), and runOnJS or
PanResponder in React Native. Skips node_modules, build output, and any line
that contains `motion-lint-ignore`. Exit 0: clean. 1: findings. 2: bad input.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

CSS = {".css", ".scss", ".less"}
CODE = CSS | {".html", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}
SKIP = {"node_modules", ".git", "dist", "build", ".next", ".expo"}
RULES = (
    (
        "transition-all",
        r"transition(?:-property|Property)?['\"]?\s*:\s*['\"`]?all\b|\btransition-all\b",
        "name the exact properties",
    ),
    (
        "scale-zero",
        r"\bscale(?:3d)?\(\s*0(?:\.0+)?\s*[,)]|\bscale['\"]?\s*:\s*0(?:\.0+)?\s*[,}]",
        "start from scale(0.95) and opacity 0",
    ),
    ("ease-in", r"(?<![\w-])ease-in(?![\w-])|['\"]easeIn['\"]", "use ease-out or a custom curve"),
    (
        "zoom-disabled",
        r"user-scalable\s*=\s*(?:no|0)\b|maximum-scale\s*=\s*1(?:\.0+)?(?![.\d])",
        "set inputs to 16px instead",
    ),
    ("run-on-js", r"\brunOnJS\b", "use scheduleOnRN from react-native-worklets"),
    ("pan-responder", r"\bPanResponder\b", "use Gesture.Pan() from gesture-handler"),
)
COMPILED = tuple((name, re.compile(pattern), fix) for name, pattern, fix in RULES)
COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
# Outside CSS, "/*" can sit in a string such as a glob, so only a comment that opens a line counts.
BLOCK_RE = re.compile(r"^[ \t]*/\*.*?\*/", re.DOTALL | re.MULTILINE)
MOTION_RE = re.compile(r"(?<![\w-])(?:transform|translate|scale|rotate|animation(?:-name)?)\s*:")
PAGE_RE = re.compile(r"(?:^|,)\s*(?:html|body|:root|\*)\s*(?:,|$)")


def css_findings(text: str) -> list[tuple[int, str, str]]:
    found: list[tuple[int, str, str]] = []
    stack: list[str] = []
    start = 0
    for match in re.finditer(r"[{};]", text):
        chunk, line = text[start : match.start()].strip(), text.count("\n", 0, match.start()) + 1
        start = match.end()
        if match.group() == "{":
            stack.append(chunk)
            continue
        if chunk and stack:
            hover = any(":hover" in s for s in stack)
            gated = any(s.startswith("@media") and re.search(r"hover\s*:\s*hover", s) for s in stack)
            if hover and not gated and MOTION_RE.search(chunk):
                found.append((line, "ungated-hover", "wrap in @media (hover: hover) and (pointer: fine)"))
            if re.match(r"(?:-webkit-)?user-select\s*:\s*none", chunk) and PAGE_RE.search(stack[-1]):
                found.append((line, "page-user-select", "limit it to controls"))
        if match.group() == "}" and stack:
            stack.pop()
    return found


def lint(path: Path) -> list[str]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()
    text = (COMMENT_RE if path.suffix in CSS else BLOCK_RE).sub(lambda m: re.sub(r"[^\n]", " ", m.group()), raw)
    found = [
        (number, name, fix)
        for number, line in enumerate(text.splitlines(), start=1)
        if not line.lstrip().startswith("//")
        for name, pattern, fix in COMPILED
        if pattern.search(line)
    ]
    if path.suffix in CSS:
        found += css_findings(text)
    return [f"{path}:{n}: {name}: {fix}" for n, name, fix in sorted(found) if "motion-lint-ignore" not in lines[n - 1]]


def main(argv: list[str]) -> int:
    paths = [Path(a) for a in argv[1:]]
    if not paths or any(not p.exists() for p in paths):
        print(__doc__, file=sys.stderr)
        return 2
    files = [
        f
        for p in paths
        for f in ([p] if p.is_file() else sorted(p.rglob("*")))
        if f.is_file() and f.suffix in CODE and not (p.is_dir() and SKIP & set(f.relative_to(p).parts))
    ]
    if not files:
        print("error: 0 files checked", file=sys.stderr)
        return 2
    findings = [finding for f in files for finding in lint(f)]
    print("\n".join(findings) if findings else f"ok: {len(files)} files")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
