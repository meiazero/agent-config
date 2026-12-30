"""Offline tests for verify_citations.py; HTTP calls are replaced by canned responses."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

SCRIPT_PATH = Path(__file__).resolve().parent / "verify_citations.py"
SPEC = importlib.util.spec_from_file_location("verify_citations", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
vc = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vc)

ENTRY = {"_key": "k", "title": "A study of things", "author": "Smith, Jane", "year": "2020", "doi": "10.1/x"}
UNKNOWN = {"_key": "n", "title": "A completely unknown title here", "author": "Nobody, N", "year": "2020"}
NO_HITS = {
    "https://api.crossref.org/works?": {"message": {"items": []}},
    "https://api.openalex.org/": {"results": []},
}


def crossref_msg(title: str, year: int, family: str, updated_by: list | None = None) -> dict:
    msg = {"DOI": "10.1/x", "title": [title], "author": [{"family": family}], "issued": {"date-parts": [[year]]}}
    if updated_by:
        msg["updated-by"] = updated_by
    return {"message": msg}


def fake_http(routes: dict):
    def fn(url: str, retries: int = 3):
        for prefix, value in routes.items():
            if url.startswith(prefix):
                if isinstance(value, Exception):
                    raise value
                return value
        return None

    return fn


class CheckEntryTests(unittest.TestCase):
    def check(self, routes: dict, entry: dict = ENTRY) -> dict:
        with (
            mock.patch.object(vc, "http_json", fake_http(routes)),
            mock.patch.object(vc, "arxiv_search", lambda *a, **k: []),
        ):
            return vc.check_entry(entry)

    def test_matching_doi_is_verified(self) -> None:
        res = self.check({"https://api.crossref.org/works/": crossref_msg("A study of things", 2020, "Smith")})
        self.assertEqual(res["status"], "verified")

    def test_doi_pointing_to_another_paper_is_mismatch(self) -> None:
        res = self.check({"https://api.crossref.org/works/": crossref_msg("Unrelated work on birds", 2020, "Smith")})
        self.assertEqual(res["status"], "mismatch")

    def test_retraction_notice_is_retracted(self) -> None:
        notice = [{"DOI": "10.1/notice", "type": "retraction", "source": "retraction-watch"}]
        res = self.check({"https://api.crossref.org/works/": crossref_msg("A study of things", 2020, "Smith", notice)})
        self.assertEqual(res["status"], "retracted")

    def test_datacite_doi_is_verified(self) -> None:
        dc = {
            "data": {
                "attributes": {
                    "titles": [{"title": "tool: 1.0"}],
                    "publicationYear": 2019,
                    "creators": [{"familyName": "Brett"}],
                    "publisher": "Zenodo",
                }
            }
        }
        entry = {
            "_key": "d",
            "title": "tool: 1.0",
            "author": "Brett, Matthew",
            "year": "2019",
            "doi": "10.5281/zenodo.1",
        }
        self.assertEqual(self.check({"https://api.datacite.org/dois/": dc}, entry)["status"], "verified")

    def test_unresolved_doi_is_doi_not_found(self) -> None:
        self.assertEqual(self.check({})["status"], "doi-not-found")

    def test_title_without_hits_is_not_found(self) -> None:
        self.assertEqual(self.check(NO_HITS, UNKNOWN)["status"], "not-found")

    def test_title_without_hits_is_uncertain_when_a_source_was_down(self) -> None:
        down = urllib.error.HTTPError("u", 429, "Too Many Requests", {}, None)
        res = self.check({**NO_HITS, "https://api.openalex.org/": down}, UNKNOWN)
        self.assertEqual(res["status"], "uncertain")

    def test_skipped_retraction_check_is_uncertain(self) -> None:
        hit = {"message": {"items": [crossref_msg("A study of things", 2020, "Smith")["message"]]}}
        down = urllib.error.URLError("down")
        no_doi = {k: v for k, v in ENTRY.items() if k != "doi"}
        res = self.check({"https://api.crossref.org/works?": hit, "https://api.crossref.org/works/": down}, no_doi)
        self.assertEqual(res["status"], "uncertain")

    def test_broken_arxiv_response_counts_as_failed_source(self) -> None:
        def broken_arxiv(*args, **kwargs):
            return vc.ET.fromstring(b"<feed")

        with (
            mock.patch.object(vc, "http_json", fake_http(NO_HITS)),
            mock.patch.object(vc, "arxiv_search", broken_arxiv),
        ):
            res = vc.check_entry(UNKNOWN)
        self.assertEqual(res["status"], "uncertain")


class CliTests(unittest.TestCase):
    def run_cli(self, bib_text: str, *flags: str) -> int:
        with tempfile.TemporaryDirectory() as tmp:
            bib = Path(tmp) / "refs.bib"
            bib.write_text(bib_text, encoding="utf-8")
            with (
                mock.patch("sys.argv", ["verify_citations.py", str(bib), "--delay", "0", *flags]),
                mock.patch.object(vc, "http_json", fake_http({})),
                mock.patch("sys.stdout"),
                mock.patch("sys.stderr"),
            ):
                return vc.main()

    def test_bib_without_entries_is_bad_input(self) -> None:
        self.assertEqual(self.run_cli("not a bib file\n"), 2)

    def test_unknown_key_is_bad_input(self) -> None:
        self.assertEqual(self.run_cli("@article{k, title={T}, doi={10.1/x}}\n", "--keys", "missing"), 2)


if __name__ == "__main__":
    unittest.main()
