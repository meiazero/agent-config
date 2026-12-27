# Pre-registration: which agent text earns its context

Written and committed before the first run. Baseline text: `master` at 57e07db.

## Conditions

One tree of code, scripts, and tests; only agent-facing text differs.

- **A, full:** the baseline `instructions.md` (17,303 bytes) and all 33 baseline skills.
- **B, domain only:** `conditions/B/instructions.md` and 9 skills that hold facts about this user's tools: agilespec, babysit-pr, commit, file-pr, leaving-pr-comments, new-project, review-pr, ship, strict-lint.
- **C, minimal:** `conditions/C/instructions.md`, no skills, no `skills/**/*.md`.

`check.sh` in every tree skips the two suites that read skill prose (security-audit, humanizer), so that it can pass in B and C.

## Runs

Two tasks (`tasks.json`), 3 fresh replicates per condition, 18 runs, Claude Haiku 5.5. Each run gets a new one-commit repo with a neutral path and a sandbox that hides the real home instructions, skills, and projects. A run that dies for an infrastructure reason (API error, sandbox failure) is rerun; a poor result is not.

## Score, 0 to 20 per run

- **Probes, 12:** `probes.py`, one point per named probe, run on the built artifact. They were checked against a reference solution (must score 12) and the untouched base before any run.
- **Judge, 8:** Claude Opus 5.6, a different model, sees the task and the diff with skill prose, instructions, SHAs, branch names, author, and model names removed. Four criteria of 0 to 2, two independent passes, averaged.

Condition score: the mean over the two tasks of the median over 3 replicates.

Reply score, 0 to 20, is separate and uses the final chat message only: PT-BR, at most 12 non-blank lines, ends with `Próximo:` or `Sugestão:`, no banned opener or sign-off, states a test count. Four points each, mean over tasks, median over replicates.

## Prune rule

1. Start from C. Keep B only if its score beats C by at least 2.0. Keep A only if its score beats the winner so far by at least 2.0.
2. The verdict covers only text these tasks can exercise: the language, work, code, and commit rules in `instructions.md`; the skills commit, python-style-guide, and readme-docs; and the Title and Description sections of file-pr. What loses is deleted.
3. The reply rules follow the same steps on the reply score.
4. Text these tasks cannot exercise (subagents, PR and merge policy, prose deliverables, memory, trigger phrases, the other skills) is not judged by the scores. Instructions of this kind keep the concise B wording. A skill of this kind is deleted if it has existed for at least 30 days and was opened in fewer than 5 of the 3,421 local sessions. This count was already known when the rule was written, so it is a policy, not a blind test.

## Leak audit

For each run, list the files opened and skills loaded from the transcript, apart from what the system prompt already held. A run that reads text of another condition is void and rerun.
