---
name: scientific-writing
description: Draft or audit scientific text bound to its evidence. Use before writing or editing a paper, dissertation, or academic proposal, asked or not, for pre-submission reviews, ABNT included, refereeing others' manuscripts, responses to reviewers, availability statements, and when checking a .bib or DOI for fabricated, mismatched, or retracted references.
license: MIT
metadata:
  version: "3.4"
  skill-author: K-Dense Inc. (rewritten for LaTeX empirical-SE and ML writing)
---

# Scientific Writing

## Purpose

Write and audit scientific text without fabricating evidence or hiding uncertainty. Every number, claim, and citation traces to a script output, dataset, or opened source. Human authors make all scientific decisions and approve the final text.

## Non-negotiable rules

**No fabrication.** Never invent or autocomplete citations, DOIs, URLs, quotations, results, values, denominators, sample sizes, units, effect sizes, or tests. Never invent software/model versions, dataset snapshot dates, methods, deviations, approvals, author roles, funding, conflicts, availability statements, or AI-use disclosures. Insert a marker (see Draft and revise) instead of plausible boilerplate.

**Evidence binding.** Every empirical number must trace to a script and output file logged in the provenance table. Every literature claim must trace to a `.bib` entry whose source you or the authors opened. Search snippets, memory, generated summaries, and other papers' reference lists are discovery aids, never support.

**Scientific fidelity.**
- Separate observation, estimate, interpretation, and speculation. Match verbs to the study design (an observational study never "shows that X causes Y").
- Label analyses honestly: confirmatory (fixed before inspecting relevant data), exploratory, or descriptive. Never relabel post hoc analyses as planned.
- Accompany every number with its concept name, unit/scale, denominator, `n`, analysis subset, and uncertainty where applicable. Distinguish zero from missing, unmeasured, and not applicable.
- Non-significance is not equivalence; crossing a threshold is not practical importance.
- Report negative, null, failed, and inconclusive results belonging to the study record, including falsified hypotheses.
- Name specific sources of bias, error, or transportability limits and their likely direction. Never write a generic "more research is needed" paragraph.

**Citations.** Verify every `.bib` entry against an opened authoritative record (publisher page, DOI landing page, arXiv, DBLP, or PDF). Run `scripts/verify_citations.py` on the `.bib` first to catch fabricated, mismatched, or retracted entries; it proves existence, not support. Omit unconfirmed fields rather than guessing. Cite the original source for any method, dataset, or result. Details: [references/citation_styles.md](references/citation_styles.md).

**Outside readers.** Never cite internal repo docs, notes, brainstorm/review files, or private projects in reader-facing text. Under double-blind review, write self-citations in the third person ("Author et al. showed"), never "our prior work".

**AI use and contributions.** Never add or delete an AI-use disclosure unilaterally. Ask the authors which tools were used, for what, and how outputs were verified, then place the disclosure per venue policy. For contribution statements, use exact CRediT role names confirmed by the authors.

## Before writing

0. Pick the mode from the user's role before opening any file: their own paper goes to Draft, Audit, or Respond; someone else's submission they were assigned to review (alone or as an authorized co-reviewer) goes to Referee and its gate. If the role is unclear ("revisa este PDF"), ask first.
1. Read `README.md`, `AGENTS.md`, the provenance table (`EVIDENCE.md` or README section), `main.tex`, and the target section.
2. Open the reply with one line, in the language of the chat: the files you worked from and the plan.
3. Draft first, then ask with the draft. Make wording, ordering, framing, and result-selection choices yourself and list each under the reply in one line ("Framed the contribution as X; correct if wrong"). Stop to ask before drafting only when the target venue is unknown (it sets limits and framing), two contradictory framings are equally supported, or results look incomplete or disagree with the provenance table. Never invent a missing fact to keep drafting; leave a marker.

## Modes

### Draft and revise (default)

- Edit `.tex` or `.md` in place, keeping the document's language and touching only the requested part.
- Bind every new number to the provenance table. If none exists and editing `README.md` is in scope, add `## Where each number comes from` next to `main.tex` (`Number in the text | Where | Script → Output`). Otherwise, report the missing provenance table in chat.
- Build TeX projects with a bare `latexmk`; keep engine and flags in `latexmkrc` (or `~/.latexmkrc`), never on the CLI.
- Markers: use existing preamble macros (`\hl{}`, `\todo{}`, `\res{}`, `[XXX]`), defaulting to `[XXX]` for pending run values. Verify or cut unsupported claims and citations; never tag them.
- References: [references/paper_structure.md](references/paper_structure.md) (structure), [references/writing_principles.md](references/writing_principles.md) (prose), [references/figures_tables.md](references/figures_tables.md) (tables).
- For systematic reviews or mapping studies, read and follow the applicable guideline: PRISMA 2020 or the Kitchenham and Petersen guidelines.

### Audit (revisar, auditar, pre-submission)

For the authors' own paper. To referee someone else's manuscript, use Referee.

Change no files. Rank findings as Critical, Important, or Minor, citing `file:line`, evidence, and affected core claim.

**Core claims first.** Identify at most three core claims (the ones without which the paper is not worth publishing) and the table, figure, or theorem supporting each. Rank findings strictly by impact on a core claim, never by volume:
- **Critical:** breaks the evidence chain, so current evidence no longer supports the claim (main result contradicts its table, gain disappears under equal training data, test-set tuning drives the headline number, main proof breaks).
- **Important:** narrows the claim so it holds over a smaller scope or leaves a piece unverified (missing strongest baseline or key ablation, single dataset backing a broad claim).
- **Minor:** leaves all claims intact (overstated wording, non-consequential numeric typo, missing minor detail). A confirmed typo is still Minor.

Submission blockers (step 6) sit outside this scale: double-blind leaks or page-limit overflows are Critical with core claim `none`.

After findings and withdrawn candidates, close by rewriting each core claim. Make it the strongest statement the evidence actually supports (e.g., "state of the art on all datasets" → "best on two of three datasets, tied with the strongest baseline on the third").

**Counter-check every candidate finding.** Search the body, appendix, and supplementary material for existing defenses, then write the authors' strongest defense in one sentence. Report only findings whose evidence overcomes that defense. Turn "not reported" into an author question rather than assuming "not done". List withdrawn candidates at the end (one line each with reason). Base severity solely on evidence. Never soften it for deadlines or acceptance odds.

1. **Framing vs. data.** Check whether title, abstract, introduction, or conclusion still asserts claims weakened or disproved by the results.
2. **Novelty per contribution.** Split contributions into atomic items C1…Cn with page and verbatim sentence, skipping pure result claims ("best on X"). For each novelty claim ("first", "only", "new"), launch one read-only subagent per item in parallel. Brief each with the item and the cutoff date (submission deadline, preprint date, or today's date stated in the report), never your opinion. Each returns the closest pre-cutoff prior work and what the item adds. Open both texts yourself and quote overlapping passages before reporting any novelty finding.
3. **Numbers across sections.** Reconcile abstract, introduction, results, tables, figures, and conclusion against the provenance table, including denominators, percentages, units, time spans, and boundary inequalities (`<` vs `<=`).
4. **Unit of inference.** Verify confidence intervals and tests resample the independent unit (repo, project, scene, region, subject), not correlated sub-items. Report tiny-`n` strata descriptively and verify claimed significance is mathematically reachable at that `n`.
5. **Construct validity and leakage.** Check for oracle circularity (ground truth derived from the evaluated tool). Check for selection filters using a compared tool's features, test data used for tuning, and spatial or temporal split overlap.
6. **Submission blockers.** Run from the paper root and report counts and locations:

   ```bash
   # Unresolved markers (add any macro the preamble defines)
   grep -rnE '\\hl\{|\\todo\{|\\res\{|\[XXX\]|Lorem ipsum|XPTO|Escola X|NÃO VERIFICADO|\bTODO\b|\bTBD\b' --include='*.tex' .
   # Fabricated, mismatched, or retracted references (exit 1 = some entry needs a human)
   python3 -I <skill-dir>/scripts/verify_citations.py <file>.bib
   # Duplicate keys, missing fields, malformed DOIs, lost acronym capitals
   python3 -I <skill-dir>/scripts/bib_lint.py <file>.bib
   # Undefined citations and references in the last build log
   grep -nE "Citation .* undefined|Reference .* undefined" *.log
   # Double-blind leaks outside comments: fill the names from the project (authors, institutions, clusters, usernames)
   grep -rniHE '<author>|<institution>|github\.com/<user>|our (prior|previous) work' --include='*.tex' . | grep -vE ':[0-9]+:\s*%'
   # Page count of the existing build, to compare with the call's body and reference limits
   pdfinfo main.pdf | grep Pages
   ```

   Also verify `\author`, acknowledgments, and PDF metadata under double-blind review; a working artifact availability link (anonymous hosting like 4open.science or anonymized Zenodo when blind); and any required GenAI disclosure.

### Referee (parecer, peer review of someone else's manuscript)

Before opening the manuscript, confirm the user is the assigned reviewer or an authorized co-reviewer and that the venue's policy allows this assistance; many venues forbid uploading submissions to AI tools. If either is unclear, stop and ask. Confidentiality here overrides every other rule in this skill: skip `verify_citations.py`, Audit step 2 (novelty subagents), and any web search, citation API, or subagent that would receive manuscript text, figures, or its reference list. Run only the local Audit checks: core claims with counter-checks, steps 1 and 3-5, and the step 6 greps. Then write the report per [references/peer_review.md](references/peer_review.md). The user reads the full submission, verifies every point, and signs the report; never draft an accept/reject decision for them.

### Respond to reviewers (rebuttal, resposta aos revisores)

Triage every comment into a table before writing. Make the agreed manuscript changes first, then answer each comment in its first sentence with the location of the change, or of the existing text when no change is needed. Follow [references/reviewer_response.md](references/reviewer_response.md). Never promise an experiment the authors have not agreed to run.

## Language

Match the file's language: American English for international venues, PT-BR for Brazilian dissertations/proposals (decimal comma `15,1\%` in prose, `$1{,}6$` in math). Never translate unless asked.

## Skill boundaries

- `humanizer`: sentence-level AI prose polish (pair with this skill on every prose deliverable).
- `scientific-figures`: plots and every kind of diagram.
- Project `AGENTS.md`: cluster commands, dataset paths, and project macros.

## References

- [references/paper_structure.md](references/paper_structure.md): drafting or auditing full sections, paper arguments, or ML presentation.
- [references/writing_principles.md](references/writing_principles.md): precision, hedging, verb tense by section, and complete reporting.
- [references/citation_styles.md](references/citation_styles.md): adding, verifying, or cleaning `.bib` entries, including `verify_citations.py` statuses.
- [references/figures_tables.md](references/figures_tables.md): building or auditing tables.
- [references/peer_review.md](references/peer_review.md): refereeing someone else's manuscript: confidentiality, comment format, and proportionate requests.
- [references/reviewer_response.md](references/reviewer_response.md): triaging reviews, response letters, and conference rebuttals.
- [references/availability_statements.md](references/availability_statements.md): data and code availability, replication packages, compute, and venue checklists.
- [references/abnt_ufc.md](references/abnt_ufc.md): PT-BR ABNT documents (`UFCdoc` class): citations, acronyms, `\fonte` floats, table overflow, and builds.
