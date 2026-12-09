# Consolidate

Argument: the story ID. Run only after user validation. Edit no source code or story specs.

1. Read the story specs, `docs/specs/project/`, and changed code. If specs and code conflict, leave affected project specs untouched and report the exact discrepancy for resolution.
2. Promote into project specs only what future stories need, merging cleanly:
   - `acceptance.md` → `backlog.md`: update the story summary.
   - `design.md` → `architecture.md`: architectural decisions and dependency rules.
   - `views.md` → `ui.md`: durable UI conventions (not screen descriptions), even if existing screens already follow them.
   - `tables.md` → `database.md`: durable persistence conventions (not table definitions), even if models/migrations already follow them.
3. **ADRs.** Promote a story decision to an ADR only when all three hold: hard to reverse, surprising to future readers, and born of a real trade-off. For each:
   - Create `adr-draft-<n>.md` in the story folder using the team's template/language (or [FORMATS.md](FORMATS.md)).
   - Add an entry to `decisions.md` with ID `ADR-DRAFT-<story>-<n>`, `Status: proposed`, and `Source` pointing to the draft.
   - If replacing an earlier decision, list it under `Supersedes` in the draft while keeping the earlier entry `accepted` until [publish](PUBLISH.md) confirms team acceptance.
4. **Bindings.**
   - Verify every `Affects` pattern matches at least one file via `git ls-files --cached --others --exclude-standard -- ':(top,glob)<pattern>'` (empty output is stale, except `**`). Propose updated patterns for moved or renamed files.
   - Add only newly governed files to `Affects`, preferring directories.
   - List needed ADR code tags (`file:symbol` + one-line reason) under `## Tag sites` in each ADR draft for publish mode.
5. Report:
   - project spec updates;
   - ADR drafts ready to publish;
   - proposed code tags and enforceable checks;
   - obsolete earlier stories as [archive](SKILL.md#archive) candidates;
   - remaining Definition of Done items.
6. Wait for approval. Move approved archive candidates via `git mv`. Check off the story in `backlog.md` only once consolidation is approved and every Definition of Done item is satisfied. An unreviewed ADR draft does not keep the story open: the prior decision continues binding while the no-mode report tracks the draft until published.

Run consolidation for every story, even if nothing promotes. Never check boxes in `definition-of-done.md` — it is a reusable template; report pending items instead.
