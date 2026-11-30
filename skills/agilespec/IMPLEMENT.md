# Implement

Argument: the story's id. Start only from approved specs.

1. Read the story's specs and `docs/specs/project/`. Before editing a file, read the accepted `decisions.md` entries that affect it. Use the names in `glossary.md` for new identifiers.
2. Implement the approved design, views, and tables, and make no unrelated changes. Stop and ask when the specs conflict, or when the code would have to break an accepted ADR. When the code you must change has no tests, pin its current behavior first with the `legacy-change` skill.
3. Write tests for every Normal Case and Edge Case in `acceptance.md`. Iterate on the affected tests, then run the full suite once before reporting.
   When the work or the user's feedback changes an approved requirement, design, view, or schema, update the story file in the same change, so the specs never trail the code.
4. Tag code with an ADR id only where the [tag rule](SKILL.md#decisions-live-outside-the-repo) calls for it.
5. Report:
   - the changes, and the tests you ran with their results;
   - open issues;
   - how to validate the story by hand;
   - the Definition of Done items still pending;
   - the new files that an ADR's `Affects` should cover, for the consolidate mode.

A PR for the story follows the repo's PR rules, and the `file-pr` skill when available. It has `Closes #<id>` only when `<id>` is a real GitHub issue.

Do not touch the project specs, do not consolidate, and do not mark the story done. Wait for the user to validate it.
