#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown-it-py==4.3.0", "mdit-py-plugins==0.7.0", "PyYAML==6.0.4"]
# ///
"""Check local Markdown links, heading anchors, and Agent Skills metadata."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml
from markdown_it import MarkdownIt
from mdit_py_plugins.anchors import anchors_plugin
from mdit_py_plugins.front_matter import front_matter_plugin

SCRIPT_REF = re.compile(r"`((?:\.\./[\w-]+/)?scripts/[\w./-]+)")
REPO_REF = re.compile(r"`(?:~/Projects/tools/agent-config|<agent-config>)/([\w./-]+)(?=[ `])")
MAX_DESCRIPTION = 1024  # Agent Skills specification limit


def read_document(path: Path) -> tuple[set[str], list[tuple[int, str]], list[str]]:
    parser = MarkdownIt("commonmark").enable("table").use(anchors_plugin, min_level=1, max_level=6)
    if path.name == "SKILL.md":
        parser.use(front_matter_plugin)
    env: dict = {}
    tokens = parser.parse(path.read_text(encoding="utf-8"), env)
    anchors = {token.attrGet("id") for token in tokens if token.type == "heading_open"}
    links: list[tuple[int, str]] = []
    errors: list[str] = []
    for token in tokens:
        for child in token.children or []:
            target = child.attrGet("href") if child.type == "link_open" else child.attrGet("src")
            if target is not None:
                links.append(((token.map or [0])[0] + 1, target))
    links.extend((ref["map"][0] + 1, ref["href"]) for ref in env.get("references", {}).values())
    if path.name == "SKILL.md":
        metadata = next((token.content for token in tokens if token.type == "front_matter"), None)
        if metadata is None:
            errors.append("missing YAML frontmatter")
        else:
            try:
                fields = yaml.safe_load(metadata)
            except yaml.YAMLError as error:
                errors.append(f"invalid YAML frontmatter: {error}")
            else:
                if not isinstance(fields, dict):
                    errors.append("skill metadata must be a YAML mapping")
                else:
                    errors.extend(
                        f"skill metadata requires a nonempty string: {key}"
                        for key in ("name", "description")
                        if not isinstance(fields.get(key), str) or not fields[key].strip()
                    )
                    if fields.get("name") != path.parent.name:
                        errors.append(f"skill name {fields.get('name')!r} must match its directory")
                    if len(str(fields.get("description"))) > MAX_DESCRIPTION:
                        errors.append(f"description is longer than {MAX_DESCRIPTION} characters")
    return anchors, links, errors


def run_all(root: Path) -> list[str]:
    root = root.resolve()
    if not root.is_dir():
        return [f"not a directory: {root}"]
    errors: list[str] = []
    documents: dict[Path, tuple[set[str], list[tuple[int, str]], list[str]]] = {}
    for path in sorted(root.rglob("*.md")):
        if ".git" in path.relative_to(root).parts:
            continue
        try:
            documents[path] = read_document(path)
        except (OSError, UnicodeError) as error:
            errors.append(f"{path.relative_to(root)}: {error}")
    for source, (_, links, metadata_errors) in documents.items():
        label = source.relative_to(root)
        errors.extend(f"{label}: {error}" for error in metadata_errors)
        text = source.read_text(encoding="utf-8")
        errors.extend(
            f"{label}: missing repo file: {ref}" for ref in REPO_REF.findall(text) if not (root / ref).exists()
        )
        skill = next((parent for parent in source.parents if (parent / "SKILL.md").is_file()), None)
        if skill:
            errors.extend(
                f"{label}: missing script: {ref}" for ref in SCRIPT_REF.findall(text) if not (skill / ref).is_file()
            )
        for line, target in links:
            url = urlsplit(target)
            if url.scheme or url.netloc:
                continue
            dest = (source.parent / unquote(url.path)).resolve() if url.path else source
            try:
                dest.relative_to(root)
            except ValueError:
                errors.append(f"{label}:{line}: link escapes checked directory: {target}")
                continue
            if not dest.exists():
                errors.append(f"{label}:{line}: broken relative link: {target}")
            elif url.fragment and dest in documents and unquote(url.fragment) not in documents[dest][0]:
                errors.append(f"{label}:{line}: broken anchor #{unquote(url.fragment)} in {dest.relative_to(root)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root", nargs="?", type=Path, default=Path.cwd(), help="Directory to check (default: current directory)"
    )
    args = parser.parse_args()
    errors = run_all(args.root)
    if errors:
        for error in errors:
            print(f"FAIL {error}", file=sys.stderr)
        return 1
    print("ok   Markdown links, heading anchors, and skill metadata")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
