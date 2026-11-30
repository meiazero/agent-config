# Consolidate

Argument: the story's id. Start only after the user has validated the implementation. Change no source code and no story spec.

1. Read the story's specs, `docs/specs/project/`, and the code the story changed. If the specs and the code disagree, leave the project specs they affect unchanged and report the exact difference for the user to resolve.
2. Move into the project specs only what later stories need, and merge it with what is already there:
   - `acceptance.md` to `backlog.md`: adjust the story's summary.
   - `design.md` to `architecture.md`: architectural decisions and dependency rules.
   - `views.md` to `ui.md`: UI conventions to keep, not screen descriptions. Record a convention even when the existing screens already follow it.
   - `tables.md` to `database.md`: persistence conventions to keep, not table definitions. Record a convention even when the models, schemas, or migrations already follow it.
3. **ADRs.** A story decision becomes an ADR only when all three of these hold: it is hard to reverse, a future reader would be surprised by it, and it came out of a real trade-off between alternatives. For each one:
   - Write `adr-draft-<n>.md` in the story folder, with the team's ADR template and language, or the template in [FORMATS.md](FORMATS.md) when there is none.
   - Add a `decisions.md` entry with id `ADR-DRAFT-<story>-<n>`, `Status: proposed`, and the draft as its `Source`.
   - When the story replaces an earlier decision, the draft names it in `Supersedes`. The earlier entry stays `accepted` and keeps binding the code until the team accepts the replacement in [publish](PUBLISH.md).
4. **Bindings.**
   - Check that every `Affects` pattern still matches a file with `git ls-files --cached --others --exclude-standard -- ':(top,glob)<pattern>'`. A pattern with empty output is stale, except `**`. Propose the new pattern for each one the story moved or renamed.
   - Add to an entry's `Affects` only the new files its constraint really governs, preferring their directory.
   - List the places where the code needs an ADR tag, as `file:symbol` and a one-line reason. Write that list under `## Tag sites` in each ADR draft, so a later publish session can apply it.
5. Report:
   - the spec changes;
   - the ADR drafts for the user to publish;
   - the proposed tags and enforceable checks;
   - the earlier stories whose specs this one made obsolete, as [archive](SKILL.md#archive) candidates;
   - the Definition of Done items still pending.
6. Wait for approval. Move the archive candidates the user approved with `git mv`. Check the story off in `backlog.md` only when consolidation is approved and every Definition of Done item is met. A draft waiting for the team's review doesn't hold the story open: the earlier decision keeps binding the code meanwhile, and the no-mode report keeps listing the draft until publish settles it.

Consolidation runs for every story, even when nothing moves up. `definition-of-done.md` is a template applied to every story: never check its boxes. Pending items belong in the report.
