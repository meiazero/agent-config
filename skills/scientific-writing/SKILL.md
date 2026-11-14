---
name: scientific-writing
description: Draft, revise, or audit scientific text bound to its evidence. Use for a paper, dissertation, thesis, spec, proposal, or research deck, or a pre-submission review; de-slopping goes to humanizer, plots and diagrams to orx-figures, ABNT/UFC LaTeX to abnt-latex.
license: MIT
metadata:
  version: "3.0"
  skill-author: K-Dense Inc. (rewritten for LaTeX empirical-SE and ML writing)
---

# Scientific Writing

## Purpose

Write and review scientific text without inventing evidence or hiding uncertainty. Every number, claim, and citation traces to a script output, a dataset, or an opened source. The human authors make the scientific decisions and approve the final text.

## Non-negotiable rules

**No fabrication.** Never invent or complete citations, DOIs, URLs, quotations, results, values, denominators, sample sizes, units, effect sizes, tests, software or model versions, dataset snapshot dates, methods, deviations, approvals, author roles, funding, conflicts, availability statements, or AI-use disclosures. Write a marker (see Draft and revise) instead of plausible boilerplate.

**Evidence binding.** Every empirical number in the text traces to a script and its output file, recorded in the project's provenance table. Every factual claim from the literature traces to a `.bib` entry whose source you or the authors opened. Search snippets, memory, generated summaries, and another paper's reference list are discovery aids, not support.

**Scientific fidelity.**
- Keep observation, estimate, interpretation, and speculation separate. Match each verb to the design: an observational or correlational study does not "show that X causes Y".
- Label analyses by their real provenance: confirmatory (fixed before looking at the relevant data), exploratory, or descriptive. Never relabel a post hoc analysis as planned.
- Every number carries its concept name, unit and scale, denominator, n, analysis subset, and uncertainty where one exists. Distinguish zero from missing, not measured, and not applicable.
- Non-significance is not equivalence. A threshold crossing is not practical importance.
- Report negative, null, failed, and inconclusive results that belong to the study record, including hypotheses the data killed.
- Limitations name a specific source of bias, error, or transportability limit and its likely direction. No generic "more research is needed" paragraph.

**Citations.** Verify each `.bib` entry against an opened record (publisher page, DOI landing page, arXiv, DBLP, or the PDF). Omit a field you cannot confirm rather than guess it. Cite the original source for a method, dataset, or result. Details: [references/citation_styles.md](references/citation_styles.md).

**Outside readers.** Never cite internal repo docs, notes, brainstorm or review files, or private projects in text meant for reviewers or readers. Under double-blind review, self-citations are in the third person ("Author et al. showed"), never "our prior work".

**AI use and contributions.** Never write or remove an AI-use disclosure on your own: ask the authors which tool was used, for what, and how its output was verified, then place it where the venue's current policy says. If the venue asks for a contribution statement, use the exact CRediT role names and only roles the authors confirm.

## Before writing

1. Read the project's `README.md`, `AGENTS.md`, provenance table (`EVIDENCE.md` or a README section), `main.tex`, and the target section.
2. Start the reply by naming that base: `Base: <paths>. Plano: <one line>.`
3. Ask a question only for an open scientific decision that the repo does not record.

## Modes

### Draft and revise (default)

- Edit the `.tex` or `.md` file in place, in the document's language. Change only the part the user named.
- Bind every new number to the provenance table. If the project has none, add a `## Where each number comes from` section to the README next to `main.tex`, with columns `Number in the text | Where | Script → Output`.
- Markers: use the macros the project defines in its preamble (`\hl{}`, `\todo{}`, `\res{}`, `[XXX]`). With no convention, write `[XXX]` for a number that is waiting for a run and `[NÃO VERIFICADO]` for an unverified claim or citation.
- Structure by paper type: [references/paper_structure.md](references/paper_structure.md). Prose rules: [references/writing_principles.md](references/writing_principles.md). Tables: [references/figures_tables.md](references/figures_tables.md).
- A systematic review or mapping study follows PRISMA 2020 or the Kitchenham and Petersen guidelines. Read the current guideline when that case arises.

### Audit (revisar, auditar, parecer, pre-submission)

Change no file. Report findings ranked Critical, Important, Minor, each with `file:line` and the evidence.

1. **Framing vs. data.** Does the title, abstract, introduction, or conclusion still claim something the project's own results weakened or disproved? Does a novelty claim ("first", "only") survive a search of related work?
2. **Numbers across sections.** Reconcile every number in the abstract, introduction, results, tables, figures, and conclusion against the provenance table. Check denominators, percentages, units, time spans, and filter thresholds (`<` vs `<=`).
3. **Unit of inference.** Confidence intervals and tests must resample the independent unit (repository, project, scene, region, subject), not correlated items inside it. Strata with very small n are reported descriptively; check that a test with that n could reach the claimed significance at all.
4. **Construct validity and leakage.** Ground truth built from the tool under evaluation (oracle circularity), selection filters that use features of a compared tool, test data reused for tuning, and spatial or temporal overlap between splits.
5. **Submission blockers.** Run from the paper root, then report counts and locations:

   ```bash
   # Unresolved markers (add any macro the preamble defines)
   grep -rnE '\\hl\{|\\todo\{|\\res\{|\[XXX\]|NÃO VERIFICADO|\bTODO\b|\bTBD\b' --include='*.tex' .
   # Undefined citations and references in the last build log
   grep -nE "Citation .* undefined|Reference .* undefined" *.log
   # Double-blind leaks outside comments: fill the names from the project (authors, institutions, clusters, usernames)
   grep -rniHE '<author>|<institution>|github\.com/<user>|our (prior|previous) work' --include='*.tex' . | grep -vE ':[0-9]+:\s*%'
   # Page count of the existing build, to compare with the call's body and reference limits
   pdfinfo main.pdf | grep Pages
   ```

   Also check `\author`, acknowledgments, and PDF metadata under double-blind review; an artifact availability statement with a working link (anonymous hosting such as 4open.science or an anonymized Zenodo record when the review is blind); and a GenAI disclosure if the venue requires one.

## Language

Inherit the language of the file: American English for international venues, PT-BR for a Brazilian dissertation or proposal. In PT-BR, prose uses a decimal comma (`15,1\%`) and math uses `$1{,}6$`. Never translate an existing file unless asked.

## Skill boundaries

- `humanizer`: AI-sounding prose. Run it with this skill on every prose deliverable; this skill handles evidence and method, not style.
- `abnt-latex`: ABNT and UFCdoc macros, `\fonte{}`, acronyms, and ABNT citations.
- `orx-figures`: plots and method diagrams.
- The project's `AGENTS.md`: cluster commands, dataset paths, and project-specific macros.

## References

- [references/paper_structure.md](references/paper_structure.md): load when drafting or auditing a whole section or the paper's argument.
- [references/writing_principles.md](references/writing_principles.md): load when revising prose for precision, hedging, or complete reporting.
- [references/citation_styles.md](references/citation_styles.md): load when adding, verifying, or cleaning `.bib` entries.
- [references/figures_tables.md](references/figures_tables.md): load when building or checking a table.
