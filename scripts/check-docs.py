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
REF_LINK_RE = re.compile(r"^[ ]{0,3}\[[^\]]+\]:\s*(.*?)\s*$")
INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)*?\1")
BLOCK_SCALAR_RE = re.compile(r"^[|>][0-9+-]*(?:\s*(?:#.*)?)$")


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


def _parse_single_line_scalar(raw: str, key: str) -> tuple[str | None, str | None]:
    """Parse a strict single-line YAML scalar; reject block scalars and unclosed quotes."""
    val = raw.strip()
    if not val:
        return None, None
    if BLOCK_SCALAR_RE.match(val):
        return None, f"{key}: multiline block scalar {val!r} is not supported; use a single line"
    if val[0] in ("'", '"'):
        quote = val[0]
        i = 1
        out: list[str] = []
        closed = False
        while i < len(val):
            ch = val[i]
            if quote == '"' and ch == "\\":
                if i + 1 >= len(val):
                    return None, f"{key}: unclosed double quote in frontmatter"
                out.append(val[i + 1])
                i += 2
                continue
            if quote == "'" and ch == "'" and i + 1 < len(val) and val[i + 1] == "'":
                out.append("'")
                i += 2
                continue
            if ch == quote:
                closed = True
                i += 1
                break
            out.append(ch)
            i += 1
        if not closed:
            return None, f"{key}: unclosed {quote} quote in frontmatter"
        trailing = val[i:].strip()
        if trailing and not trailing.startswith("#"):
            return None, f"{key}: unexpected trailing content after closing {quote} in frontmatter"
        return "".join(out), None
    # Strip trailing inline YAML comment preceded by whitespace.
    unquoted = re.sub(r"\s+#.*$", "", val).strip()
    return unquoted, None


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, list[str]]:
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return None, []
    fields: dict[str, str] = {}
    errors: list[str] = []
    lines = m.group(1).splitlines()
    for idx, line in enumerate(lines):
        if not line or line.startswith((" ", "\t", "#")):
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key in ("name", "description"):
            parsed, err = _parse_single_line_scalar(value, key)
            if err:
                errors.append(err)
                continue
            if parsed is None:
                if idx + 1 < len(lines) and lines[idx + 1].startswith((" ", "\t")):
                    errors.append(f"{key}: multiline value is not supported; use a single line")
                else:
                    fields[key] = ""
            else:
                fields[key] = parsed
    return fields, errors


def _extract_target_token(raw: str) -> str:
    s = raw.strip()
    if not s:
        return ""
    if s.startswith("<") and ">" in s:
        return s[1 : s.index(">")]
    return s.split()[0]


def extract_link_targets(line: str) -> list[str]:
    """Extract inline [text](target) with balanced parens and [ref]: target definitions."""
    targets: list[str] = []

    ref_match = REF_LINK_RE.match(line)
    if ref_match:
        tok = _extract_target_token(ref_match.group(1))
        if tok:
            targets.append(tok)
        return targets

    i = 0
    n = len(line)
    while i < n:
        if line[i] == "[" and (i == 0 or line[i - 1] != "!"):
            close_b = line.find("]", i + 1)
            if close_b != -1 and close_b + 1 < n and line[close_b + 1] == "(":
                pos = close_b + 2
                depth = 1
                in_angle = False
                in_quote = ""
                while pos < n and depth > 0:
                    ch = line[pos]
                    if ch == "\\" and pos + 1 < n:
                        pos += 2
                        continue
                    if in_quote:
                        if ch == in_quote:
                            in_quote = ""
                    elif in_angle:
                        if ch == ">":
                            in_angle = False
                    else:
                        if ch == "<":
                            in_angle = True
                        elif ch in ('"', "'") and pos > close_b + 2 and line[pos - 1].isspace():
                            in_quote = ch
                        elif ch == "(":
                            depth += 1
                        elif ch == ")":
                            depth -= 1
                            if depth == 0:
                                break
                    pos += 1
                if depth == 0:
                    tok = _extract_target_token(line[close_b + 2 : pos])
                    if tok:
                        targets.append(tok)
                    i = pos + 1
                    continue
        i += 1

    return targets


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
        fm, fm_errors = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if fm is None:
            errors.append(f"{skill_md.relative_to(root)}: missing YAML frontmatter")
            continue
        if fm_errors:
            for err in fm_errors:
                errors.append(f"{skill_md.relative_to(root)}: {err}")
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
        non_fenced = iter_non_fenced_lines(text)
        pending_ref_line: int | None = None
        for line_no, raw_line in non_fenced:
            line = INLINE_CODE_RE.sub("", raw_line)
            if pending_ref_line is not None and line_no == pending_ref_line + 1:
                pending_ref_line = None
                if line.strip():
                    targets = [_extract_target_token(line)]
                else:
                    targets = []
            else:
                pending_ref_line = None
                ref_m = REF_LINK_RE.match(line)
                if ref_m and not ref_m.group(1).strip():
                    pending_ref_line = line_no
                    continue
                targets = extract_link_targets(line)

            for target in targets:
                if target.startswith(("http://", "https://", "mailto:", "tel:")):
                    continue
                if any(ch in target for ch in ("<", ">", "{", "}")):
                    continue
                # Skip illustrative example paths like `url` or `link`.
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
