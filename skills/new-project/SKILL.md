---
name: new-project
description: Start a new project from the owner's GitHub templates. Use when the user asks for a new project, app, SaaS, study, replication package, boilerplate, or scaffold, including "novo projeto", "cria um projeto", "boilerplate".
---

# New project

New projects start from a template repository, never from a blank folder or a hand-written
scaffold. The template already passes its checks; the job here is to copy it, rename it,
and prove it still passes.

## Templates

| Kind | Template | Default parent | Docs inside the template |
| --- | --- | --- | --- |
| TypeScript SaaS (Hono API + TanStack Start web on Cloudflare Workers, D1, Better Auth) | `meiazero/saas-ts-boilerplate` | `~/Projects/apps/` | `README.md`, `docs/use-this-template.md`, `docs/configuration.md` |
| Python research code (uv, staged `make reproduce`, cluster bootstrap, manifests, `make export` to a paper repo) | `meiazero/python-research-boilerplate` | `~/Projects/research/` | `README.md`, `docs/use-this-template.md`, `AGENTS.md` |

No other template exists. For any other kind of project (LaTeX paper, Go), say so and
stop; do not improvise one. When the kind is unclear, ask which of the two.

## Workflow

1. **Collect the inputs.** Ask in one short question for whatever is missing:
   - name: kebab-case; it becomes the repo name (and, for the SaaS, the Workers and the
     D1 database name);
   - SaaS: package scope, default `@<name>`;
   - Python: package name, default the name in snake_case;
   - visibility: default `--private`;
   - parent folder: the template's default above.
2. **Confirm, then create.** Creating a GitHub repository is outward-facing: show the
   exact command and wait for a yes.

   ```bash
   cd <PARENT> && gh repo create <NAME> --template <TEMPLATE> --private --clone
   ```

3. **Install the tools.** `mise trust && mise install`. Run every later command through
   `mise exec --`: the tools and hooks are not on the shell's PATH otherwise.
4. **Rename and verify.** From the new repo root, run the block in
   `docs/use-this-template.md` step 2 exactly, each command prefixed with `mise exec --`
   (`--no-color` matters on machines that color `git grep`). The SaaS block installs and
   tests; the Python block also installs the hooks, makes the rename commit, then
   regenerates the outputs from the clean tree and commits them. Then check that nothing
   is left:

   ```bash
   git grep --no-color -n -e saas-ts-boilerplate -e '@app/'                          # SaaS
   git grep --no-color -n -e python-research-boilerplate -e research_boilerplate   # Python
   ```

   Both must print nothing. A failure in the block is a template bug: report `file:line`
   and the cause, fix it in the new repo only if the user asks, and say it should also be
   fixed in the template.
5. **Local env (SaaS only).** Copy `apps/api/.dev.vars.example` to `apps/api/.dev.vars`
   and `apps/web/.env.example` to `apps/web/.env`, and fill `BETTER_AUTH_SECRET` with
   `openssl rand -base64 32`, as the template README's Quick start does. Never print the
   secret.
6. **Commit (SaaS).** Run `mise exec -- pnpm check` (it needs the `check-types` run
   above), then one commit, `chore: rename template to <NAME>`, through
   `mise exec -- git commit`. The Python block already committed. Push only when the user
   asks.
7. **Hand over.** Do not start a dev server or a long run. Print the next commands and
   what is still manual, then end with the undo: `gh repo delete <OWNER>/<NAME>` plus
   removing the local folder.
   - SaaS: `mise exec -- pnpm db:migrate`, `mise exec -- pnpm dev`; manual steps are
     `docs/use-this-template.md` sections 4 to 6 (D1 database id, production hosts and
     `vars`, Worker secrets, GitHub secrets).
   - Python: replacing the toy dataset is `docs/use-this-template.md` section 3, and
     `make export PAPER_DIR=<paper-repo>` is section 4. Remind the user to delete the
     README's "Use this template" section.

## Rules

- The SaaS brand ("App" title, sidebar mark, `EMAIL_FROM`) is separate from the name.
  Change it only when the user gives one.
- Do not add features, packages, or docs during scaffolding. The new project starts as an
  exact renamed copy; changes come as separate, requested work. For Python, the toy study
  stays until the user brings the real data.
- Improvements that apply to every future project belong in the template repository, not
  only in the new copy. Say so when one comes up.
