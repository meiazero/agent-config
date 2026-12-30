#!/usr/bin/env python3
"""Deterministic pre-pass for mechanical AI writing tells (skills/humanizer)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)*?\1")
MD_LINK_URL_RE = re.compile(r"(\[[^\]]+\])\([^)]+\)")

MIN_TITLE_WORDS = 3
MAX_BOLD_SPANS = 2
AI_WORDS_RE = re.compile(
    r"\b("
    r"additionally|align with|boasts|bolstered|deep dive|delve|enduring|fostering|"
    r"garner|interplay|intricate|intricacies|meticulous|meticulously|multifaceted|"
    r"pivotal|showcase|showcasing|tapestry|testament|underscores|underscoring|vibrant"
    r")\b",
    re.IGNORECASE,
)
EN_DASH_PUNCT_RE = re.compile(r"(?<!\d)–|–(?!\d)")
DOUBLE_DASH_RE = re.compile(r"(?:^|\s)--(?:\s|$)")
BOLD_SPAN_RE = re.compile(r"\*\*[^*\n]+\*\*")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
EMOJI_RE = re.compile(
    r"[\U0001F300-\U0001FAFF\U0001F1E6-\U0001F1FF\u2600-\u27BF"
    r"\u231A\u231B\u23E9-\u23F3\u23F8-\u23FA\u20E3\uFE0F]"
)
CURLY_QUOTE_RE = re.compile(r"[“”‘’]")
PLACEHOLDER_RE = re.compile(
    r"\[(?:Your Name|Article Title|link to [^\]]+|Describe [^\]]+)\]"
    r"|\b\d{4}-XX-XX\b"
    r"|\b(?:INSERT_SOURCE_URL\w*|PASTE_\w+_URL_HERE|SOURCE_PUBLISHER)\b"
    r"|example\.com/source\d*"
    r"|\((?:Add your URL here|If available)\)",
    re.IGNORECASE,
)
TRACKING_RE = re.compile(
    r"utm_source=(?:chatgpt\.com|openai|copilot\.com)"
    r"|referrer=grok\.com"
    r"|contentReference\[oaicite:\d+\]"
    r"|↩"
)


def is_title_case_heading(heading_text: str) -> bool:
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", heading_text)
    if len(words) < MIN_TITLE_WORDS:
        return False
    # Ignore first word and all-caps acronyms (e.g. API, PR, YAML).
    tail = [w for w in words[1:] if not w.isupper()]
    capitalized = [w for w in tail if w[0].isupper()]
    return len(capitalized) >= MIN_TITLE_WORDS and len(capitalized) >= len(tail) * 0.6


def scan_text(text: str, label: str = "<stdin>", *, skip_frontmatter: bool = False) -> list[str]:
    findings: list[str] = []
    lines = text.splitlines()
    in_fence = False
    fence_char = ""
    fence_len = 0
    start_idx = 0

    # Markdown rules and YAML metadata share delimiters, so exclusion must be explicit.
    if skip_frontmatter and lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                start_idx = idx + 1
                break

    for line_no in range(start_idx + 1, len(lines) + 1):
        raw = lines[line_no - 1]
        fence_match = FENCE_RE.match(raw)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and not raw[fence_match.end() :].strip():
                in_fence = False
                fence_char = ""
                fence_len = 0
                continue
        if in_fence:
            continue

        # §26 scans raw line (including link targets).
        findings.extend(
            f"{label}:{line_no}:§26: tracking/citation artifact {m.group(0)!r}" for m in TRACKING_RE.finditer(raw)
        )

        # Strip inline code before prose/placeholder scans, but keep link targets for §25.
        without_code = INLINE_CODE_RE.sub("", raw)
        findings.extend(
            f"{label}:{line_no}:§25: placeholder {m.group(0)!r}" for m in PLACEHOLDER_RE.finditer(without_code)
        )

        prose = MD_LINK_URL_RE.sub(r"\1", without_code)

        findings.extend(
            f"{label}:{line_no}:§8: high-frequency AI word {m.group(0)!r}" for m in AI_WORDS_RE.finditer(prose)
        )

        if "—" in prose or EN_DASH_PUNCT_RE.search(prose) or DOUBLE_DASH_RE.search(prose):
            findings.append(f"{label}:{line_no}:§15: em/en/double dash punctuation")

        if len(BOLD_SPAN_RE.findall(prose)) > MAX_BOLD_SPANS:
            findings.append(f"{label}:{line_no}:§16: 3+ bold spans on one line")

        h_match = HEADING_RE.match(prose)
        if h_match and is_title_case_heading(h_match.group(2)):
            findings.append(f"{label}:{line_no}:§18: title-case heading {h_match.group(2)!r}")

        if EMOJI_RE.search(prose):
            findings.append(f"{label}:{line_no}:§19: decorative emoji")

        if CURLY_QUOTE_RE.search(prose):
            findings.append(f"{label}:{line_no}:§20: curly quotation mark")

    return findings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Scan prose for mechanical AI writing tells (humanizer pre-pass).")
    parser.add_argument("files", nargs="*", help="Files to scan (defaults to stdin)")
    parser.add_argument(
        "--skip-frontmatter",
        action="store_true",
        help="Skip an initial --- block when the input is known to contain YAML metadata",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit with code 1 if any findings are reported",
    )
    args = parser.parse_args(argv[1:])

    all_findings: list[str] = []
    if not args.files or args.files == ["-"]:
        all_findings.extend(scan_text(sys.stdin.read(), "<stdin>", skip_frontmatter=args.skip_frontmatter))
    else:
        for file_arg in args.files:
            path = Path(file_arg)
            all_findings.extend(
                scan_text(path.read_text(encoding="utf-8"), str(path), skip_frontmatter=args.skip_frontmatter)
            )

    for item in all_findings:
        print(item)

    if args.check and all_findings:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
