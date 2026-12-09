# Setup

Run before the first story when `docs/specs/project/` is missing. Change no code.

If specs already live in `AgileSpec/`, skip setup: propose `git mv AgileSpec docs/specs`, update `AgileSpec/` paths in `decisions.md` and agent instruction files, and wait for approval.

1. Read the code, README, and existing docs. Draft `architecture.md` from current reality (not plans): modules, responsibilities, dependency rules, and stack.
2. Ask the user for binding ADRs (links, exports, or pasted text). Write one `decisions.md` entry per ADR, propose `Affects` from code, and ask for path confirmation. If none exist yet, create `decisions.md` with only its header, note in the report that team ADRs are pending, and continue.
3. Draft `backlog.md` from user-specified issues (`gh issue list`) and `definition-of-done.md` from [FORMATS.md](FORMATS.md). Ask which cross-cutting non-functional requirements apply to every story (latency, accessibility, security) and add each as a line in Definition of Done.
4. Draft this line for the repo's agent instructions: "Before creating, editing, or moving a file, read the accepted entries in `docs/specs/project/decisions.md` whose Affects match its old or new path. When you move or rename a matched file, update that Affects pattern." Because this skill only loads for story work, this line keeps standalone fixes compliant.
5. Show all drafts and wait for approval. Once approved, write the files and add the line to the canonical instruction file (usually `AGENTS.md`) plus any other instruction file (`CLAUDE.md`, `GEMINI.md`) that neither symlinks to it nor imports it with agent-native syntax (e.g., `@AGENTS.md`; plain Markdown links are ignored). Create `AGENTS.md` if none exists.

Defer `glossary.md`, `database.md`, and `ui.md` until a story needs them.
