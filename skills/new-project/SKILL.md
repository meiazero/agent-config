---
name: new-project
description: Start a project from the user's GitHub templates. Use when the user asks for a new project, scaffold, boilerplate, or novo projeto.
---

# New project

Start every new project from a template repository, never from a blank folder or hand-written scaffold. The template already passes its checks; copy it, rename it, and verify it still passes.

## Templates

List the template repositories of the signed-in GitHub account:

```bash
gh repo list --limit 1000 --json nameWithOwner,description,primaryLanguage,isTemplate \
  --jq '.[] | select(.isTemplate) | [.nameWithOwner, .primaryLanguage.name // "", .description // ""] | @tsv'
```

Add any template from another account that the user named. Read the README and the guide, `docs/use-this-template.md`, of each candidate (`gh api repos/<owner>/<repo>/contents/<path> -H 'Accept: application/vnd.github.raw'`), and pick by what they say, not by the name alone. When more than one fits, ask which. When none fits, or there is no candidate, say so and ask for the `<owner>/<repo>` of a template; without one, stop. Do not improvise. In an MVP that `ship` runs in T3 Code, `t3_project_create` makes the repo when no template fits.

## Workflow

1. **Collect inputs.** Ask in one short question for any missing values:
   - name: kebab-case; sets the repo name;
   - each other value that the guide asks for, such as a package name or scope (default: derived from the name);
   - visibility (default `--private`);
   - parent folder (default: the current folder, or the folder that holds the repo when inside one).
2. **Confirm and create.** Creating a GitHub repo is outward-facing: show the exact command, with `--public` instead of `--private` when the user chose it, and wait for confirmation.

   ```bash
   cd <PARENT> && gh repo create <NAME> --template <OWNER>/<TEMPLATE> --private --clone
   ```

   The same confirmation covers the size labels: once the repo exists, create them with the Size labels section of `repo-setup`.

3. **Install tools.** If the repo has a mise config, run `mise trust && mise install`, and prefix every subsequent command with `mise exec --` so tools and hooks are on `PATH`. Otherwise install what its README lists.
4. **Rename and verify.** From the new repo root, run the rename step of the guide verbatim, with the values filled in, including any commit it makes. Without a guide, replace the template's repo name in the tracked files, run the repo's checks, and tell the user that the template has no guide. Then search for each identifier that the rename replaced:

   ```bash
   git grep --no-color -nF -e '<TEMPLATE>' -e '<OTHER_OLD_IDENTIFIER>'
   ```

   It must return empty (`--no-color` matters when `git grep` colorizes output). Any failure in this step is a template bug: report `file:line` and cause, fix locally only if asked, and note it should be fixed upstream in the template.
5. **Local env.** If the repo ships example env files, copy each to the name its README gives, confirm with `git check-ignore` that git ignores the copy, and generate the local secrets as the README says. Never print a secret.
6. **Commit.** If the guide did not commit the rename, run the repo's full check, then commit once with the message `chore: rename template to <NAME>`. Push only when asked.
7. **Hand over.** Never start a dev server or long run. Print the next commands, the manual steps that remain in the guide and the README, and the undo (`gh repo delete <OWNER>/<NAME>` plus deleting the local folder).

## Rules

- Keep the template's visible brand and sample data unchanged unless the user provides their own.
- Add no features, packages, or docs during scaffolding. Start with an exact renamed copy; changes come later.
- Flag any improvement that belongs in the template repo rather than only the new copy.
