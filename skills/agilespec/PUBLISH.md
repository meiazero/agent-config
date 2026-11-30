# Publish

Argument: a draft id such as `ADR-DRAFT-42-1`, or the final id when a published ADR was still proposed last time. Run after the user has taken the draft to the team's ADR space and the team has decided on it.

1. Ask for the outcome if the user hasn't given it: the final id and link, or that the draft was dropped.
2. **Dropped:** remove the entry from `decisions.md`, leave any entry it was going to supersede unchanged, and set the draft file's status to `dropped`. Stop here.
3. **Published:**
   - Replace the draft id with the final id everywhere: `git grep -l --untracked 'ADR-DRAFT-42-1'` lists the files, which include `decisions.md` and the story specs. Run it again afterwards: it must find nothing.
   - Set `Source` to the link and `Status` to the status the team gave it. Set `Checked` to today only if you read the published source yourself; otherwise leave it as `—`.
4. **Still proposed:** stop here. Keep the draft file and its `## Tag sites`, and leave any entry it would supersede as it is. Run publish again with the final id once the team decides.
5. **Accepted:**
   - When the draft supersedes an entry, mark that entry `superseded by <final id>`.
   - Add the tags listed under the draft's `## Tag sites`, using the final id. This is the only code change this mode makes.
   - Delete the draft file: the source now lives with the team.
6. Report what changed.
