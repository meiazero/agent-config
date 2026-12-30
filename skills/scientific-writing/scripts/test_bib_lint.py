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
            "@proceedings{proc, title = {Proc}, booktitle = {Proc}, year = {2020}}\n"
            "@comment(@misc{hidden2, title = {Hidden}})\n"
            "@misc(e, title = {T}, month = jan)@misc{f, title = {Visible}}\n"
            "@misc{g, title = {किताब}}\n@misc{h, title = {कुतुब}}\n"
            "@inproceedings{i, author = {Doe, Ada}, title = {Keynote}, crossref = {p}}\n"
            "@proceedings{p, title = {Proceedings}, year = {2020}}\n"
            '@string(label = "literal (")\n@comment{literal \\} @misc{ghost, title = {Ghost}}}\n'
            "@misc{visible, title = {A ) B}}\n"
            '@string{smallpipe = {A 6" pipe}}\n@misc{survey, title = {Field survey}}\n'
            '@string{largepipe = {A 12" pipe}}\n'
            "@misc{low, title = {Phonetics of [ɛ̀]}}\n@misc{high, title = {Phonetics of [ɛ́]}}\n"
            "@misc{v1, title = {Papers, Volume Ⅰ}}\n@misc{v4, title = {Papers, Volume Ⅳ}}\n"
            "@misc{fl, title = {ﬂight in birds}}\n@misc{fi, title = {Fight in birds}}\n"
            "@misc{c, title = {森林測量研究}}\n@misc{d, title = {森林測量研究}}\n"
        )
        entries = bib_lint.parse_bib(text)
        keys = [e.key for e in entries]
        self.assertNotIn("hidden", keys)
        self.assertNotIn("hidden2", keys)
        self.assertIn("f", keys)
        self.assertIn("visible", keys)
        self.assertNotIn("ghost", keys)
        self.assertIn("survey", keys)
        codes = [(f["key"], f["code"]) for f in bib_lint.lint(entries)]
        self.assertEqual(codes, [("d", "duplicate-work")])
        accented = bib_lint.parse_bib("@misc{x, title = {ǿresund}}\n@misc{y, title = {øresund}}\n")
        self.assertEqual([f["code"] for f in bib_lint.lint(accented)], ["duplicate-work"])

    def test_crossref_to_missing_parent_still_reports_missing_fields(self) -> None:
        entries = bib_lint.parse_bib("@article{a, crossref = {absent}}\n")
        self.assertIn("missing-field", {f["code"] for f in bib_lint.lint(entries)})


if __name__ == "__main__":
    unittest.main()
