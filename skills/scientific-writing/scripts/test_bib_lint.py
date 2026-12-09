"""Tests for bib_lint.py."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "bib_lint.py"
SPEC = importlib.util.spec_from_file_location("bib_lint", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
bib_lint = importlib.util.module_from_spec(SPEC)
sys.modules["bib_lint"] = bib_lint  # dataclasses resolve the module by name
SPEC.loader.exec_module(bib_lint)


class BibLintTests(unittest.TestCase):
    def test_flags_duplicate_key_missing_field_and_lost_acronym(self) -> None:
        text = (
            "@article{a2020,\n  author = {Doe, Jane},\n  title = {Pruning BERT},\n"
            "  journal = {J},\n  year = {2020}\n}\n"
            "@inproceedings{a2020,\n  author = {Roe, Rick},\n  title = {Other},\n  year = {2021}\n}\n"
        )
        codes = {f["code"] for f in bib_lint.lint(bib_lint.parse_bib(text))}
        self.assertTrue({"duplicate-key", "missing-field", "title-case"} <= codes, codes)

    def test_clean_entry_has_no_errors(self) -> None:
        text = (
            "@article{doe2020pruning,\n  author = {Doe, Jane and Roe, Rick},\n"
            "  title = {Pruning {BERT}},\n  journal = {J},\n  year = {2020},\n  doi = {10.1145/3510003.3510050}\n}\n"
        )
        errors = [f for f in bib_lint.lint(bib_lint.parse_bib(text)) if f["severity"] == "error"]
        self.assertEqual(errors, [])

    def test_biblatex_comments_unicode_and_nested_braces_raise_no_false_alarms(self) -> None:
        text = (
            "@comment{@misc{hidden, title = {Hidden}}}\n"
            "@article{a, author = {Doe, Jane}, title = {Upper {The NASA Study {term}}},\n"
            "  journaltitle = {J}, date = {2020-05}}\n"
            "@inproceedings{b, author = {Roe, Rick}, title = {Talk}, crossref = {proc}}\n"
            "@misc{c, title = {森林測量研究}}\n@misc{d, title = {森林測量研究}}\n"
        )
        entries = bib_lint.parse_bib(text)
        self.assertNotIn("hidden", [e.key for e in entries])
        codes = [(f["key"], f["code"]) for f in bib_lint.lint(entries)]
        self.assertEqual(codes, [("d", "duplicate-work")])


if __name__ == "__main__":
    unittest.main()
