---
name: agilespec
description: Specify, implement, consolidate, and publish user stories with living specs and external ADR bindings. Use when setting up specs, running story modes, publishing an ADR draft, or doing story/feature work in a repo with docs/specs/.
argument-hint: "setup | specify <story> | implement <story> | consolidate <story> | publish <draft-id>"
---

# AgileSpec

Short, living specs for projects where external engineering decisions shape the code. You draft and the user approves each step; every story's decisions fold back into the project specs for the next story.

Run when requested, or for story/feature work in a repo with `docs/specs/`. Quick fixes and chores outside a story skip modes and only obey `decisions.md` via the line `setup` adds to the repo's agent instructions. Never start unasked in a repo without `docs/specs/`, except for an MVP under `ship`.

## Modes

| Mode | Writes | Read first |
| --- | --- | --- |
| `setup` | `docs/specs/project/`, one line in agent instruction files | [SETUP.md](SETUP.md) |
| `specify <story>` | `docs/specs/stories/<id>-<slug>/` | [SPECIFY.md](SPECIFY.md) |
| `implement <story>` | code and tests | [IMPLEMENT.md](IMPLEMENT.md) |
| `consolidate <story>` | project specs, ADR drafts, archived story folders | [CONSOLIDATE.md](CONSOLIDATE.md) |
| `publish <draft-id>` | `decisions.md`, ADR tags in code | [PUBLISH.md](PUBLISH.md) |

Every mode stops for user approval, except that a `ship` request already approves `specify`, `implement`, and `consolidate` for its stories, and an MVP under `ship` also approves `setup`. A request authorizes only the modes it names ("specify 42" stops after specs; "specify and implement 42" runs both once specs are approved). With no mode given, read `backlog.md` and story folders, then report each open story's current mode and next step, plus every `proposed` entry in `decisions.md` with its publish ID.

File templates: [FORMATS.md](FORMATS.md).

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

Keep story specs in `stories/` while they aid maintenance. Once a later story replaces that feature and old specs go stale, propose moving the folder to `archive/` via `git mv`. Never archive an open story or one containing a non-`dropped` `adr-draft-<n>.md` (publish reads tag sites from it). The no-mode report skips `archive/`.

## Size

Long specs stop getting reviewed.

- Keep `architecture.md` under ~80 lines and each story file under ~40; when a file exceeds its limit, merge entries or move detail down into stories.
- Never repeat project specs inside a story; cite ADRs by ID only.
- Match the language of existing repo docs (default: English).

## Decisions live outside the repo

ADRs usually live in external tools agents cannot read (wikis, Confluence, Notion, docs repos). Those remain the human source of truth; `decisions.md` binds them to code in both directions across all modes.

**Decision to code.**
- `Affects` lists repo-root paths: exact files, directories ending in `/`, or globs matching `git ls-files ':(top,glob)<pattern>'` (`**` covers the whole repo). Prefer directories over file lists.
- Before editing, check the file's current path, destination path (if moving/creating), and any `ADR-` tag inside it. Re-check the final diff before reporting done, flagging any changed file a decision should cover but no `Affects` matches.
- Only `accepted` entries bind. Obey every matching `Constraint`.
- Treat `proposed` entries as warnings; mention them when they touch current work.

**Code to decision.**
- Where code would surprise a reader unaware of a decision, add one tagged comment (`# ADR-0007: episodes are never stored, see decisions.md`) so `grep -rn ADR-0007` finds every affected site.
- Skip tags where code is self-explanatory.

**IDs.**
- Preserve team IDs verbatim; never renumber.
- Name unpublished drafts `ADR-DRAFT-<story>-<n>` (e.g., `ADR-DRAFT-42-1`) until the team assigns an ID; never guess the next number.

**Sources.**
- Never copy full ADRs into the repo. A summary and constraint suffice, and copies drift.
- Whenever a tool can read an entry's `Source` (MCP, `gh`, URL), read it for every relevant entry.
- Treat login screens, empty responses, or truncated pages as unread and leave `Checked` unchanged.
- If source and summary conflict, the source wins: report the discrepancy and update the summary once confirmed.
- If no tool can read a source, work from the summary and list unchecked entries. A summary binds only after the user or team confirms its constraint and `Affects`; until then, ask before making compliance-sensitive changes.

**Enforcement.** Code can drift from decisions documented only in prose. Report any constraint enforceable by an import rule, lint rule, or test as a proposed check (using `architecture-review` to implement if needed), and add it only after approval.
