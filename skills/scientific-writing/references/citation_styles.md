# Citation Verification and BibTeX Hygiene

## Verify before formatting

Formatting cannot fix an unverified reference. For every cited work:

1. Open the source or an authoritative record (publisher page, DOI landing page, arXiv, DBLP, or PDF).
2. Confirm it supports the exact claim you cite it for.
3. Verify authors, title, venue, year, and version (preprint vs. published).
4. Copy identifiers verbatim from that record.
5. Check for errata, retractions, or a published version superseding a preprint.

Never cite a source nobody read for that claim, and never copy a DOI, quote, or reference from generated text, search snippets, or another paper's bibliography without opening the original.

## BibTeX entries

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
