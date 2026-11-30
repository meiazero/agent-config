# Setup

Run when `docs/specs/project/` is missing, before the first story. Change no code.

A repo with specs in an `AgileSpec/` folder needs no setup: propose `git mv AgileSpec docs/specs`, then update the `AgileSpec/` paths in `decisions.md` sources and in the agent instruction files, and wait for approval.

1. Read the code, the README, and the existing docs. Draft `architecture.md` from what the code does today, not from plans. It covers modules, their responsibilities, which module may depend on which, and the stack.
2. Ask the user for the ADRs that bind this repo: links, exports, or pasted text. Write one `decisions.md` entry per ADR, propose its `Affects` from the code, and ask the user to confirm the paths. If the user has none to give yet, write `decisions.md` with its header and no entries, say in the report that the team's ADRs are still to come, and go on.
3. Draft `backlog.md` from the issues the user points to (`gh issue list`), and `definition-of-done.md` from the template in [FORMATS.md](FORMATS.md). Ask which non-functional requirements every story must meet, such as response time, accessibility, or security checks. Each one becomes a line of the Definition of Done.
4. Draft this line for the repo's agent instructions: "Before creating, editing, or moving a file, read the accepted entries in `docs/specs/project/decisions.md` whose Affects match its old or new path. When you move or rename a matched file, update that Affects pattern." This skill loads only for story work, so the line is what makes a quick fix outside a story respect the ADRs too.
5. Show the drafts and wait for approval. Then write the files, and add the line to the repo's canonical instruction file, usually `AGENTS.md`. Also add it to any other instruction file (`CLAUDE.md`, `GEMINI.md`) that neither is a symlink to that file nor imports it with the agent's own syntax, such as `@AGENTS.md`, because agents don't follow plain Markdown links. If the repo has no instruction file, create `AGENTS.md` with the line.

Leave `glossary.md`, `database.md`, and `ui.md` out until a story needs them.
