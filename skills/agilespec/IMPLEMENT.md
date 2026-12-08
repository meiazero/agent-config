# Implement

Argument: the story's id. Start only from approved specs.

1. Read the story specs and `docs/specs/project/`. Before editing any file, check matching accepted entries in `decisions.md`, and use `glossary.md` terms for new identifiers.
2. Build the approved design, views, and tables without unrelated edits. Stop and ask if specs conflict or code would violate an accepted ADR. If modifying untested code, pin its current behavior first via `legacy-change`.
3. Write tests covering every Normal Case and Edge Case in `acceptance.md`. Iterate on affected tests, then run the full suite before reporting.
   Whenever implementation or user feedback alters an approved requirement, design, view, or schema, update the story spec in the same change so specs never drift.
4. Add ADR code tags only where the [tag rule](SKILL.md#decisions-live-outside-the-repo) applies.
5. Report:
   - changes made and test commands with results;
   - open issues;
   - manual validation steps;
   - remaining Definition of Done items;
   - new files that an ADR's `Affects` should cover (for consolidation).

Open PRs per repo rules (using `file-pr` when available), adding `Closes #<id>` only when `<id>` is a real GitHub issue.

Leave project specs untouched, do not consolidate, and do not mark the story done — wait for user validation.
