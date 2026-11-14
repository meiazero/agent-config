---
name: new-project
description: Start a new project from the owner's GitHub templates. Use when the user asks for a new project, app, SaaS, boilerplate, or scaffold, including "novo projeto", "cria um projeto", "boilerplate".
---

# New project

New projects start from a template repository, never from a blank folder or a hand-written
scaffold. The template already passes lint, types, unit, and e2e; the job here is to copy
it, rename it, and prove it still passes.

## Templates

| Kind | Template | Docs inside the template |
| --- | --- | --- |
| TypeScript SaaS (Hono API + TanStack Start web on Cloudflare Workers, D1, Better Auth) | `meiazero/saas-ts-boilerplate` | `README.md`, `docs/use-this-template.md`, `docs/configuration.md` |

No other template exists yet. For any other kind of project (Python research, LaTeX
paper, Go), say so and stop; do not improvise one.

## Workflow

1. **Collect the inputs.** Ask in one short question for whatever is missing:
   - name: kebab-case, it becomes the repo, the Workers, and the D1 database name;
   - package scope: default `@<name>`;
   - visibility: default `--private`;
   - parent folder: default `~/Projects/apps/`.
2. **Confirm, then create.** Creating a GitHub repository is outward-facing: show the
   exact command and wait for a yes.

   ```bash
   cd <PARENT> && gh repo create <NAME> --template meiazero/saas-ts-boilerplate --private --clone
   ```

3. **Rename.** From the new repo root, run the rename exactly as
   `docs/use-this-template.md` step 2 gives it (`--no-color` matters on machines that
   color `git grep`). Then check that nothing is left:

   ```bash
   git grep --no-color -n -e saas-ts-boilerplate -e '@app/'   # must print nothing
   ```

4. **Install and verify.** One-shot commands, run them yourself:

   ```bash
   mise trust && mise install
   mise exec -- pnpm install
   mise exec -- pnpm check-types && mise exec -- pnpm check && mise exec -- pnpm test
   ```

   A failure here is a template bug: report `file:line` and the cause, fix it in the new
   repo only if the user asks, and say it should also be fixed in the template.
5. **Local env.** Copy `apps/api/.dev.vars.example` to `apps/api/.dev.vars` and
   `apps/web/.env.example` to `apps/web/.env`, and fill `BETTER_AUTH_SECRET` with
   `openssl rand -base64 32`, as the template README's Quick start does. Never print the
   secret.
6. **Commit.** One commit, `chore: rename template to <NAME>`, through
   `mise exec -- git commit` (the hooks need pnpm). Push only when the user asks.
7. **Hand over.** Do not start the dev server. Print the commands for the user:

   ```bash
   mise exec -- pnpm db:migrate
   mise exec -- pnpm dev
   ```

   Then list what is still manual, pointing at `docs/use-this-template.md` sections 4 to
   6: the D1 database id, the production hosts and `vars`, the Worker secrets, and the
   GitHub secrets. End with the undo: `gh repo delete <OWNER>/<NAME>` plus removing the
   local folder.

## Rules

- The brand ("App" title, sidebar mark, `EMAIL_FROM`) is separate from the name. Change
  it only when the user gives one.
- Do not add features, packages, or docs during scaffolding. The new project starts as an
  exact renamed copy; changes come as separate, requested work.
- Improvements that apply to every future project belong in the template repository, not
  only in the new copy. Say so when one comes up.
