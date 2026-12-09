# Refereeing a Manuscript

For reviewing someone else's submission as an assigned referee. The user is accountable for the report: they read the full submission, verify every point, rewrite comments in their own judgment, and submit through the venue's system.

## Confidentiality gate

Before opening any file:

1. Confirm the user is the assigned reviewer or an authorized co-reviewer for this submission.
2. Confirm the venue's reviewer policy allows AI assistance for this task. Many venues forbid uploading submissions to AI tools; if the policy forbids it or is unclear, stop and tell the user.
3. Ask about conflicts of interest. If one requires recusal under the venue's policy (recent collaboration, same institution, personal or financial ties), stop and tell the user to contact the editor; do not review. Note topics outside the user's competence so the report names them instead of guessing.

While reviewing:
- Keep the manuscript, supplements, and draft report local. Never send their text, figures, or reference list to web search, citation APIs (including `verify_citations.py`), grammar or plagiarism tools, or subagents on other services.
- Novelty checks use only the user's own searches or published work already known to them; never search with text taken from the submission.
- Never reuse the submission for anything else, and delete local copies when the venue requires it.

## Workflow

1. **Scope.** Record the submission type, venue, review form fields, and which materials are actually available (paper, supplement, artifact). Write "not reported" or "not available for review" for anything missing; never infer it.
2. **Neutral map.** Before judging, summarize in a few lines: research question, design and unit of inference, data, comparators, metrics, and the core claims (at most three).
3. **Claim-to-evidence check.** For each core claim, name the table, figure, or analysis supporting it and whether direction, magnitude, subset, and uncertainty match the claim. Apply the Audit checks in SKILL.md: counter-check every candidate finding against the authors' strongest defense, unit of inference, construct validity, and leakage.
4. **Methods and reporting.** Check design against the question, analysis against design, multiplicity, effect sizes with uncertainty, threats to validity, and the artifact's availability. Reporting completeness is not design quality; never turn missing items into a score.
5. **Draft comments.**

## Comment format

Rank comments as major (affects a core claim) or minor (leaves claims intact). Each comment states:

- **Location:** section, page, line, table, or figure.
- **Observation:** what the paper says or does.
- **Evidence or criterion:** why it is a problem, citing the paper's own content or a published standard.
- **Why it matters:** which claim it weakens and how.
- **Requested action:** the smallest change that resolves it.

Request new experiments only when a core claim cannot stand without them. Prefer narrowing the claim, clarification, a sensitivity analysis, or a stated limitation when that suffices. Open the report with a short neutral summary and the paper's real strengths, specific to this paper.

## Channels

- **Comments to authors:** the full scientific review, strengths, and major and minor comments.
- **Confidential comments to the editor:** only conflicts, competence limits, assistance disclosure if the venue asks, or substantiated integrity concerns. Never hide ordinary criticism there, and never accuse; describe the observable evidence.

## Rules

- Never fabricate manuscript details, analyses you did not run, or a reproduction you did not perform.
- Never draft the accept/reject recommendation or score; the user decides. You may list which comments bear most on that decision.
- Keep the tone professional and specific; criticize the work, never the authors.
- Under double-blind review, never try to identify the authors.
