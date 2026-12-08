# Specify

Argument: the story's id or issue. Change no code.

1. Read `docs/specs/project/`, the story's `backlog.md` line, its issue (`gh issue view <n>`), and the code it touches. If the repo uses GitHub issues and none exists for the story, ask before creating one.
2. Gather matching `decisions.md` entries and read their sources per [SKILL.md](SKILL.md#decisions-live-outside-the-repo).
3. [Check the story](#check-the-story), then run the [interview](#interview) until no assumption remains.
4. Write `acceptance.md` and `design.md` under `stories/<id>-<slug>/` (plus `views.md` for UI changes and `tables.md` for schema changes) using [FORMATS.md](FORMATS.md):
   - `design.md`: modules, classes, functions, endpoints, libraries, and external calls to add or edit, citing every relevant ADR by ID.
   - `views.md`: screens, layout, components, navigation, and interactions.
   - `tables.md`: tables, columns, relationships, and constraints (the sole place for schema changes).
5. Show the specs and wait for approval. Do not implement.

## Check the story

Validate the story before writing specs:

- **Value.** Every story must deliver visible user or business value. Standalone plumbing is a task inside the story that needs it; research is a time-boxed spike ending in a decision. If a story will not fit in one implementation session, treat it as an epic and propose a split.
- **Roles.** Name every role using the feature; writing for one role often hides another's needs.
- **Requirement quality.** Requirements must be correct, unambiguous, complete, consistent with existing specs, verifiable, and prioritized. Turn vague words ("fast", "friendly", "intuitive") into numbers or concrete behavior, and rewrite any sentence mixing "and" and "or" to have one interpretation.
- **Boundaries.** Confirm inclusiveness for every limit ("up to 3" → `< 3` or `<= 3`); never guess.
- **Dependencies.** If blocked on an unbuilt story, keep the user's priority and stub the missing dependency (e.g., fixed data) instead of reordering the backlog.

## Acceptance criteria

- **Normal Case** covers expected flows; **Edge Cases** cover invalid input, failures, empty/max states, and every boundary.
- Partition each input into equivalence classes and pick one representative per class plus boundary and off-by-one values (e.g., month → `< 1`, `1–12`, `> 12`, plus `0, 1, 12, 13`).
- Every criterion must be verifiable via an automated test or one concrete manual step.
- Nothing outside `acceptance.md` gets built; list side ideas as candidate stories in the report.

## Interview

Ask only about decisions that affect acceptance criteria, contracts, schemas, or ADRs. Fill non-blocking content gaps with global placeholders (`Lorem ipsum`, `XPTO`, `[XXX]`) and list them in the report. Structure questions as a dependency tree.

- Ask at most 5 unblocked questions per round, most blocking first.
- Number questions and include a recommended answer phrased so "yes" accepts it.
- Recompute unblocked questions after each round.
- Look up facts answerable from code, issues, or `decisions.md` yourself — never ask the user.
- Surface any design conflict with an accepted ADR explicitly; never override it silently.
- Resolve terminology collisions (two names for one concept, or one name for two) and record the chosen term in `glossary.md` (creating it on first use).

Stop once nothing is assumed, and skip the interview entirely when existing specs settle every choice.
