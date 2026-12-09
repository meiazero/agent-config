# Publish

Argument: a draft ID (e.g., `ADR-DRAFT-42-1`), or a final ID if the published ADR was previously still proposed. Run after the user brings the draft to the team's ADR space and the team decides its status.

1. If not provided, ask for the outcome: final ID and link, or dropped.
2. **Dropped:** remove the `decisions.md` entry, leave any superseded target untouched, mark the draft file `dropped`, and stop.
3. **Published:**
   - Replace the draft ID with the final ID everywhere (`git grep -l --untracked 'ADR-DRAFT-42-1'` covers `decisions.md` and story specs); re-run `git grep` to confirm zero matches remain.
   - Update `Source` to the published link and `Status` to the team's status. Set `Checked` to today only if you read the published source directly; otherwise leave `—`.
4. **Still proposed:** stop. Keep the draft file (with `## Tag sites`) and leave any superseded target untouched until the team decides, then re-run `publish` with the final ID.
5. **Accepted:**
   - Mark any superseded entry as `superseded by <final id>`.
   - Apply the code tags listed under `## Tag sites` using the final ID (the only code edit publish makes).
   - Delete the draft file now that the team's ADR is the source of truth.
6. Report what changed.
