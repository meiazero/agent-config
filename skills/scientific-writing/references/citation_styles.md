# Citation Verification and BibTeX Hygiene

## Verify before formatting

Formatting cannot repair an unverified reference. For each cited source:

1. Open the source or an authoritative record: the publisher page, DOI landing page, arXiv, DBLP, or the PDF.
2. Confirm that it supports the exact proposition you cite it for.
3. Confirm authors, title, venue, year, and version (preprint or published).
4. Copy identifiers exactly from that record.
5. Check for a correction, retraction, or a published version that supersedes a preprint.

Do not cite a source nobody read for that proposition. Do not copy a DOI, quotation, or reference from generated text, a search snippet, or another paper's reference list without opening it.

## BibTeX entries

- Omit a field you cannot confirm (volume, pages, publisher) rather than guess it. Mark the entry `[NÃO VERIFICADO]` in a comment or the project's verification log until it is checked.
- Use the entry type the record supports: `@inproceedings` for conference papers, `@article` for journals, `@misc` or `@online` for software, datasets, and web pages with an access date.
- Cite a published version over its preprint when both exist and say which one you used.
- One key per work. Find duplicate entries (the same DOI or title under two keys) and merge them.
- Protect capitalization that must survive the style (`{GitHub}`, `{LLM}`) instead of relying on the style to keep it.
- The venue's `.bst` or biblatex style renders the list. Do not hand-format references in the text.

## Quotations and source choice

- Verify every quotation character by character and record the page or section.
- Paraphrase from understanding, not by swapping words.
- Prefer the original source for a method, dataset, result, or tool. Cite a survey only for its synthesis.
- Do not use citation counts, venue prestige, or recency targets as a substitute for relevance.

## Citation audit

Before submission:
- every factual claim from the literature maps to a `.bib` entry that was opened;
- every in-text `\cite` key exists in the `.bib` (the build log reports undefined citations);
- reused figures, tables, datasets, and tools are attributed;
- quotations have locators;
- no retracted or superseded source is cited without saying so.
