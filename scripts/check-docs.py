#!/usr/bin/env python3
"""Validate repo-wide doc invariants, links, anchors, skill frontmatter, and budgets."""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

MAX_DESCRIPTION_CHARS = 350
MAX_INSTRUCTIONS_BYTES = 12_288
MAX_INSTRUCTIONS_LINES = 150
REQUIRED_INSTRUCTIONS_TRIGGERS = (
    "YOUR ATTENTION IS REQUIRED",
    "você roda",
    "pode rodar",
    "monitora",
    "só X",
    "apenas X",
    "revisar",
    "revisa",
    "analisa",
    "mapeia",
    "explica",
    "me guia",
    "não entendi",
    "atualiza memória",
)

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)*?\1")


def iter_non_fenced_lines(text: str) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for idx, line in enumerate(text.splitlines(), start=1):
        m = FENCE_RE.match(line)
        if m:
            marker = m.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and not line[m.end() :].strip():
                in_fence = False
                fence_char = ""
                fence_len = 0
                continue
        if not in_fence:
            out.append((idx, line))
    return out


def github_slug(heading: str) -> str:
    # Strip markdown links [label](url) -> label and inline formatting.
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading)
    cleaned = cleaned.replace("`", "")
    cleaned = re.sub(r"<[^>]+>", "", cleaned)
    chars: list[str] = []
    for ch in cleaned.lower():
        if ch == " ":
            chars.append("-")
        elif ch in ("-", "_"):
            chars.append(ch)
        else:
            cat = unicodedata.category(ch)
            if cat[0] in ("L", "N"):
                chars.append(ch)
    return "".join(chars)


def collect_anchors(path: Path) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for _, line in iter_non_fenced_lines(path.read_text(encoding="utf-8")):
        m = HEADING_RE.match(line)
        if not m:
            continue
        base = github_slug(m.group(2))
        n = counts.get(base, 0)
        counts[base] = n + 1
        anchors.add(base if n == 0 else f"{base}-{n}")
    return anchors


def parse_frontmatter(text: str) -> dict[str, str] | None:
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return None
    fields: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if not line or line.startswith((" ", "\t", "#")):
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        val = value.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        fields[key.strip()] = val
    return fields


def check_skills(root: Path) -> list[str]:
    errors: list[str] = []
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return ["missing skills/ directory"]

    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir():
            continue
        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{entry.relative_to(root)}: missing SKILL.md")
            continue
        fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if fm is None:
            errors.append(f"{skill_md.relative_to(root)}: missing YAML frontmatter")
            continue
        name = fm.get("name", "")
        if name != entry.name:
            errors.append(
                f"{skill_md.relative_to(root)}: frontmatter name {name!r} != directory {entry.name!r}"
            )
        desc = fm.get("description", "")
        if not desc:
            errors.append(f"{skill_md.relative_to(root)}: empty description")
        elif len(desc) > MAX_DESCRIPTION_CHARS:
            errors.append(
                f"{skill_md.relative_to(root)}: description length {len(desc)} > {MAX_DESCRIPTION_CHARS}"
            )
    return errors


def check_markdown_links(root: Path) -> list[str]:
    errors: list[str] = []
    anchor_cache: dict[Path, set[str]] = {}

    def get_anchors(md_path: Path) -> set[str]:
        resolved = md_path.resolve()
        if resolved not in anchor_cache:
            anchor_cache[resolved] = collect_anchors(resolved)
        return anchor_cache[resolved]

    for md_path in sorted(root.rglob("*.md")):
        if ".git" in md_path.parts:
            continue
        text = md_path.read_text(encoding="utf-8")
        rel_src = md_path.relative_to(root)
        for line_no, raw_line in iter_non_fenced_lines(text):
            line = INLINE_CODE_RE.sub("", raw_line)
            for match in LINK_RE.finditer(line):
                raw_target = match.group(1).strip()
                if not raw_target:
                    continue
                if raw_target.startswith("<") and ">" in raw_target:
                    target = raw_target[1 : raw_target.index(">")]
                else:
                    target = raw_target.split()[0]

                if target.startswith(("http://", "https://", "mailto:", "tel:")):
                    continue
                if any(ch in target for ch in ("<", ">", "{", "}")):
                    continue
                # Skip illustrative example paths like `url` or `path/to/file`.
                if target in ("url", "link"):
                    continue

                if "#" in target:
                    file_part, anchor_part = target.split("#", 1)
                else:
                    file_part, anchor_part = target, ""

                file_part = unquote(file_part)
                anchor_part = unquote(anchor_part)

                if file_part:
                    dest = (md_path.parent / file_part).resolve()
                    try:
                        dest.relative_to(root.resolve())
                    except ValueError:
                        errors.append(f"{rel_src}:{line_no}: link escapes repo root: {target}")
                        continue
                    if not dest.exists():
                        errors.append(f"{rel_src}:{line_no}: broken relative link: {target}")
                        continue
                else:
                    dest = md_path.resolve()

                if anchor_part and dest.is_file() and dest.suffix.lower() == ".md":
                    anchors = get_anchors(dest)
                    if anchor_part not in anchors:
                        errors.append(
                            f"{rel_src}:{line_no}: broken anchor #{anchor_part} in {dest.relative_to(root)}"
                        )
    return errors


def check_instructions(root: Path) -> list[str]:
    errors: list[str] = []
    inst = root / "instructions.md"
    if not inst.is_file():
        return ["missing instructions.md"]
    raw = inst.read_bytes()
    if len(raw) > MAX_INSTRUCTIONS_BYTES:
        errors.append(
            f"instructions.md size {len(raw)} bytes exceeds budget {MAX_INSTRUCTIONS_BYTES}"
        )
    text = raw.decode("utf-8")
    lines = text.splitlines()
    if len(lines) > MAX_INSTRUCTIONS_LINES:
        errors.append(
            f"instructions.md has {len(lines)} lines, exceeding budget {MAX_INSTRUCTIONS_LINES}"
        )
    for trigger in REQUIRED_INSTRUCTIONS_TRIGGERS:
        if trigger not in text:
            errors.append(f"instructions.md missing required literal trigger: {trigger!r}")
    return errors


def extract_promotion_block(path: Path) -> str | None:
    text = path.read_text(encoding="utf-8")
    m = re.search(
        r"```[^\n]*\n(Artifact promotion procedure \(trusted parent-side code only\):.*?)```",
        text,
        re.DOTALL,
    )
    return m.group(1) if m else None


def check_security_audit_sync(root: Path) -> list[str]:
    hunting = root / "skills" / "security-audit" / "HUNTING.md"
    validation = root / "skills" / "security-audit" / "VALIDATION-AND-REPORTING.md"
    if not hunting.is_file() or not validation.is_file():
        return []
    b1 = extract_promotion_block(hunting)
    b2 = extract_promotion_block(validation)
    if b1 is None or b2 is None:
        return ["security-audit: missing fenced Artifact promotion procedure block"]
    if b1 != b2:
        return [
            "security-audit: Artifact promotion procedure block differs between "
            "HUNTING.md and VALIDATION-AND-REPORTING.md"
        ]
    return []


def run_all(root: Path) -> list[str]:
    errors: list[str] = []
    errors.extend(check_skills(root))
    errors.extend(check_markdown_links(root))
    errors.extend(check_instructions(root))
    errors.extend(check_security_audit_sync(root))
    return errors


def main() -> int:
    errors = run_all(ROOT)
    if errors:
        for err in errors:
            print(f"FAIL {err}", file=sys.stderr)
        return 1
    print("ok   docs, frontmatter, links, anchors, and budgets")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
