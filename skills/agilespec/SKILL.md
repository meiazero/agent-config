---
name: agilespec
description: Specify, implement, consolidate, and publish user stories with living specs, binding ADRs stored outside the repo to the code they constrain. Use when the user asks to set up specs, specify, implement, or consolidate a story, or publish an ADR draft, mentions AgileSpec, or works in a repo with a docs/specs/ folder.
argument-hint: "setup | specify <story> | implement <story> | consolidate <story> | publish <draft-id>"
---

# AgileSpec

Short, living specs for projects where engineering decisions outside the code shape the code. You draft and the user approves every step. Each story's decisions flow back into the project specs, so the next story starts from them.

Run when the user asks for it, or for story and feature work in a repo with a `docs/specs/` folder. A quick fix or chore outside a story starts no mode: it only follows `decisions.md`, through the line that setup adds to the repo's agent instructions. Never start the skill unasked in a repo without `docs/specs/`.

## Modes

| Mode | Writes | Read first |
| --- | --- | --- |
| `setup` | `docs/specs/project/`, one line in the agent instruction files | [SETUP.md](SETUP.md) |
| `specify <story>` | `docs/specs/stories/<id>-<slug>/` | [SPECIFY.md](SPECIFY.md) |
| `implement <story>` | code and tests | [IMPLEMENT.md](IMPLEMENT.md) |
| `consolidate <story>` | project specs, ADR drafts, archived story folders | [CONSOLIDATE.md](CONSOLIDATE.md) |
| `publish <draft-id>` | `decisions.md`, ADR tags in code | [PUBLISH.md](PUBLISH.md) |

Every mode ends by waiting for the user's approval. A request names the modes it authorizes: "specify 42" allows only the specs, while "specify and implement 42" allows both once the user approves the specs. With no mode given, read `backlog.md` and the story folders, then report each open story's current mode and what comes next, plus every `proposed` entry in `decisions.md`, with the id to pass to publish.

Templates for every file: [FORMATS.md](FORMATS.md).

## Layout

```text
docs/specs/
  project/
    backlog.md             stories in priority order, one line each, with their issue
    definition-of-done.md  completion criteria, a template applied to every story
    architecture.md        modules, responsibilities, dependency rules, stack
    decisions.md           every ADR that binds this repo, wherever the ADR lives
    glossary.md            optional: one name per domain concept
    database.md            optional: persistence conventions shared by all stories
    ui.md                  optional: UI conventions shared by all stories
  stories/
    <id>-<slug>/
      acceptance.md        Normal Case and Edge Cases
      design.md            this story's implementation decisions
      views.md             optional: this story's UI changes
      tables.md            optional: this story's schema changes
      adr-draft-<n>.md     optional: an ADR drafted during consolidation
  archive/
    <id>-<slug>/           story specs that no longer describe the code
```

`<id>` is the story's GitHub issue number, as in `42-unsubscribe`. Without GitHub issues, use `s` plus the next free number, as in `s3-unsubscribe`, so it never looks like an issue reference.

Create optional files only when a story first needs them.

## Archive

Story specs stay in `stories/` while they help someone maintain the feature. When a later story rewrites that feature and the old specs no longer describe the code, propose moving the folder to `archive/` with `git mv`. Never archive an open story, or one that still holds an `adr-draft-<n>.md` not marked `dropped`, because publish reads the draft's tag sites from that folder. The no-mode report ignores `archive/`.

## Size

People read these files to approve them, and a spec that is too long to read stops being reviewed.

- Keep `architecture.md` under about 80 lines and each story file under about 40. Past that, merge entries or move the detail down into the story.
- Never repeat in a story what the project specs already say. Cite ADRs by id and nothing more.
- Write specs in the language of the repo's existing docs. Use English when there are none.

## Decisions live outside the repo

ADRs are usually shared with other teams in a place the agent cannot read: a wiki, Confluence, Notion, or a docs repository. That document stays the source of truth for people. `decisions.md` binds each decision to the code in both directions, and every mode follows these rules.

**Decision to code.**
- Each entry's `Affects` lists paths from the repo root: a file path matches that file, a directory ending in `/` matches everything below it, and a glob matches as `git ls-files ':(top,glob)<pattern>'` does, so `**` covers the whole repo. Prefer a directory to a list of files.
- Before editing, check the file's current path, its new path when you move or create it, and any `ADR-` tag inside it. Before reporting done, check the final diff the same way, and report a changed file that a decision should cover but no `Affects` matches.
- Only `accepted` entries bind. Follow the `Constraint` of every accepted entry that affects a file you edit.
- A `proposed` entry is a warning, not a rule. Mention it to the user when it affects the work.

**Code to decision.**
- Where code would look wrong to someone who doesn't know the decision, add one comment tagged with the ADR id, like `# ADR-0007: episodes are never stored, see decisions.md`. Then `grep -rn ADR-0007` finds every place the decision shaped.
- Code that reads fine on its own gets no tag.

**Ids.**
- Keep the team's ids exactly as they are, and never renumber.
- An unpublished draft is `ADR-DRAFT-<story>-<n>`, as in `ADR-DRAFT-42-1`, until the team assigns its id. Never guess the team's next number.

**Sources.**
- Never copy a full ADR into the repo. The summary and the constraint are enough, and a full copy drifts from the source.
- When a tool can read an entry's `Source` (an MCP server, `gh` for another repository, a URL), read it for every entry that affects the work.
- A login page, an empty response, or a truncated page means the source was not read. Do not update `Checked` in that case.
- When the source and the summary disagree, the source wins. Report the difference and update the summary after the user confirms.
- When no tool can read a source, work from the summary and list the entries you could not check. A summary counts only when the user or the team confirmed its constraint and its `Affects`; until then, ask before any change whose compliance depends on that entry.

**Enforcement.** Prose alone does not stop code from drifting away from a decision. A constraint that an import rule, a lint rule, or a test could enforce goes into the report as a proposed check, which the `architecture-review` skill can help write. Add the check only after the user approves it.
