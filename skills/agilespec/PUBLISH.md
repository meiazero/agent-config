# Publish

Argument: a draft id such as `ADR-DRAFT-42-1`. Run after the user has taken the draft to the team's ADR space and the team has decided on it.

1. Ask for the outcome if the user hasn't given it: the final id and link, or that the draft was dropped.
2. **Dropped:** remove the entry from `decisions.md`, leave any entry it was going to supersede unchanged, and set the draft file's status to `dropped`. Stop here.
3. **Published:**
   - Replace the draft id with the final id everywhere: `git grep -l --untracked 'ADR-DRAFT-42-1'` lists the files, which include `decisions.md` and the story specs. Run it again afterwards: it must find nothing.
   - When the team accepted it and the draft supersedes an entry, mark that entry `superseded by <final id>`.
   - Set `Source` to the link and `Status` to the status the team gave it. Set `Checked` to today only if you read the published source yourself; otherwise leave it as `—`.
4. Add the tags listed under the draft's `## Tag sites`, using the final id. This is the only code change this mode makes. Then delete the draft file: the source now lives with the team.
5. Report what changed.
