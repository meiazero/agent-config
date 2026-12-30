---
name: new-project
description: Start a project from the owner's GitHub templates. Use when the user asks for a new project, scaffold, boilerplate, or novo projeto.
---

# New project

Start every new project from a template repository, never from a blank folder or hand-written scaffold. The template already passes its checks; copy it, rename it, and verify it still passes.

## Templates

Read `~/.config/agent-config/private-refs.md` for the repo of each template. It stays out of this repo because the templates are private. If the file or the entry is missing, ask for the template repo; never guess its name.

| Kind | Entry | Default parent | Docs inside template |
| --- | --- | --- | --- |
| TypeScript SaaS (Hono API + TanStack Start web on Cloudflare Workers, D1, Better Auth) | `SaaS template` | `~/Projects/apps/` | `README.md`, `docs/use-this-template.md`, `docs/configuration.md` |
| Python research code (uv, staged `make reproduce`, cluster bootstrap, manifests, `make export` to a paper repo) | `Python template` | `~/Projects/research/` | `README.md`, `docs/use-this-template.md`, `AGENTS.md` |

No other templates exist. For anything else (LaTeX paper, Go), say so and stop; do not improvise. Under `ship`, follow its MVP steps instead: `t3_project_create` makes the repo. If the kind is unclear, ask which of the two.

## Workflow

1. **Collect inputs.** Ask in one short question for any missing values:
   - name: kebab-case; sets the repo name (and for SaaS, the Workers and D1 database name);
   - SaaS: package scope (default `@<name>`);
   - Python: package name (default snake_case of name);
   - visibility (default `--private`);
   - parent folder (default from table above).
2. **Confirm and create.** Creating a GitHub repo is outward-facing: show the exact command and wait for confirmation.

   ```bash
   cd <PARENT> && gh repo create <NAME> --template <TEMPLATE> --private --clone
   ```

   The same confirmation covers the size labels: once the repo exists, create them with the Size labels section of `repo-setup`.

3. **Install tools.** Run `mise trust && mise install`. Prefix every subsequent command with `mise exec --` so tools and hooks are on `PATH`.
4. **Rename and verify.** From the new repo root, run step 2 of `docs/use-this-template.md` verbatim with each command prefixed by `mise exec --` (`--no-color` matters when `git grep` colorizes output). The SaaS block installs and tests; the Python block also installs hooks, commits the rename, regenerates outputs from the clean tree, and commits them. Then verify no template strings remain, with the template's repo name, without its owner, as `<TEMPLATE_NAME>`:

   ```bash
   git grep --no-color -n -e <TEMPLATE_NAME> -e '@app/'                 # SaaS
   git grep --no-color -n -e <TEMPLATE_NAME> -e research_boilerplate   # Python
   ```

   Both must return empty. Any failure in this block is a template bug: report `file:line` and cause, fix locally only if asked, and note it should be fixed upstream in the template.
5. **Local env (SaaS only).** Copy `apps/api/.dev.vars.example` to `apps/api/.dev.vars` and `apps/web/.env.example` to `apps/web/.env`, and populate `BETTER_AUTH_SECRET` with `openssl rand -base64 32` per the template README. Never print the secret.
6. **Commit (SaaS).** Run `mise exec -- pnpm check` (requires the earlier `check-types` run), then commit once via `mise exec -- git commit` with message `chore: rename template to <NAME>`. The Python block already commits. Push only when asked.
7. **Hand over.** Never start a dev server or long run. Print next commands, remaining manual steps, and the undo (`gh repo delete <OWNER>/<NAME>` plus deleting the local folder):
   - SaaS: `mise exec -- pnpm db:migrate`, `mise exec -- pnpm dev`; manual steps in `docs/use-this-template.md` sections 4–6 (D1 database ID, production hosts and `vars`, Worker secrets, GitHub secrets).
   - Python: replace toy dataset (`docs/use-this-template.md` section 3), run `make export PAPER_DIR=<paper-repo>` (section 4), and remove the README's "Use this template" section.

## Rules

- Keep the SaaS brand ("App" title, sidebar mark, `EMAIL_FROM`) unchanged unless the user provides one.
- Add no features, packages, or docs during scaffolding. Start with an exact renamed copy; changes come later. In Python, keep the toy study until the user brings real data.
- Flag any improvement that belongs in the template repo rather than only the new copy.
