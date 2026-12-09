# Citation Verification and BibTeX Hygiene

## Verify before formatting

Formatting cannot fix an unverified reference. For every cited work:

1. Open the source or an authoritative record (publisher page, DOI landing page, arXiv, DBLP, or PDF).
2. Confirm it supports the exact claim you cite it for.
3. Verify authors, title, venue, year, and version (preprint vs. published).
4. Copy identifiers verbatim from that record.
5. Check for errata, retractions, or a published version superseding a preprint.

Never cite a source nobody read for that claim, and never copy a DOI, quote, or reference from generated text, search snippets, or another paper's bibliography without opening the original.

## Automated first pass

Run `scripts/verify_citations.py` (standard library only; queries Crossref, DataCite, OpenAlex, and arXiv) before opening sources by hand. It proves a reference exists and matches its metadata; it never proves the source supports your sentence, so step 2 above still applies. Replace `<skill-dir>` with this skill's absolute path.

```bash
python3 -I <skill-dir>/scripts/verify_citations.py references.bib                    # every entry
python3 -I <skill-dir>/scripts/verify_citations.py references.bib --keys a2020,b2021 # subset
python3 -I <skill-dir>/scripts/verify_citations.py --doi 10.1038/nature14539         # bare DOIs
python3 -I <skill-dir>/scripts/verify_citations.py references.bib --json report.json # full report
```

Exit code `0` means every entry is `verified` or `found-add-doi`, `1` means at least one needs a human, and `2` means bad input (unreadable file, no entries, or unknown `--keys`). A resolving DOI alone proves nothing: for a `.bib` entry, `verified` compares title, first author, and year against the record. A bare `--doi` has none of these to compare, so there `verified` only means the DOI resolves and carries no retraction notice.

| Status | Action |
| --- | --- |
| `verified` | None. |
| `found-add-doi` | In Draft and revise, add the suggested `doi` field; the only fix to apply without asking. In Audit, report it instead. |
| `mismatch` | DOI resolves to a different work, or year/author disagree. Ask the authors which paper they meant. |
| `doi-not-found` | Typo or fabricated DOI. Search by title, then ask. |
| `uncertain` | Weak title match, year/author disagreement, expression of concern, or a source or retraction check was down. Check by hand or re-run. |
| `not-found` | Treat as fabricated until an opened record proves otherwise. Theses, reports, and grey literature may be legitimately absent. |
| `retracted` | Never cite as support. Replace it, or cite it explicitly as retracted. |
| `unverifiable` | Entry has no DOI and no title. Complete it, then re-run. |
| `error` | Lookup failed (network, rate limit). Re-run; never evidence of a bad reference. |

Report results in chat as a table (key, status, problem, proposed fix). Never write verification markers into the `.bib` or the text; fix, ask, or cut.

Hard cases:
- **Conferences without DOIs** (NeurIPS, ICML, ICLR): the script falls back to arXiv. Cite the proceedings version with a `url` to the official page, and keep `eprint` for the arXiv ID.
- **Books and chapters**: Crossref misses many; check the ISBN at the publisher or Open Library.
- **Software Heritage IDs** (`swh:1:...`): not covered; check them at the archive.
- **Non-English or old literature**: often absent from these indexes; confirm in a library catalog.

## BibTeX entries

Lint every `.bib` before submission with `scripts/bib_lint.py` (standard library only, no network). It reports duplicate keys and works, missing required fields (BibLaTeX `journaltitle`, `date`, and `crossref` count), malformed DOIs and years, single-dash page ranges, and acronyms that lose their capitals. It never edits the file. Fix errors before warnings, always from the opened record.

```bash
python3 -I <skill-dir>/scripts/bib_lint.py references.bib  # exit 1 = errors or warnings; info lines alone exit 0
```

The LaTeX build, not this linter, catches unbalanced quotes or missing commas.

- Omit unconfirmed fields (volume, pages, publisher) rather than guessing; log incomplete entries in the reply or verification log until verified.
- Match the record's entry type: `@inproceedings` for conferences, `@article` for journals, `@misc` or `@online` (with access date) for software, datasets, and web pages.
- Prefer the published version over a preprint when both exist, and state which you cited.
- Keep one key per work; merge duplicates sharing a DOI or title.
- Protect required capitalization with braces (`{GitHub}`, `{LLM}`).
- Let the venue's `.bst` or `biblatex` style format references; never hand-format them.

## Quotations and source choice

- Verify every quote character-for-character and record its page or section.
- Paraphrase from understanding, not word-swapping.
- Cite the original source for a method, dataset, result, or tool; cite surveys only for their synthesis.
- Judge relevance on content, never citation count, venue prestige, or recency quotas.

## Citation audit

Before submission, verify that:
- every literature claim maps to an opened `.bib` entry;
- every `\cite` key resolves cleanly (check build logs for undefined citations);
- all reused figures, tables, datasets, and tools are attributed;
- every quotation includes a locator;
- no retracted or superseded source is cited without disclosure.
