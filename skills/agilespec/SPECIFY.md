# Specify

Argument: the story's id or issue. Change no code.

1. Read `docs/specs/project/`, the story's line in `backlog.md`, its issue (`gh issue view <n>`), and the code it touches. If the story has no issue and the repo uses GitHub issues, ask before creating one.
2. Collect the `decisions.md` entries whose `Affects` match that code, and read their sources as described in [SKILL.md](SKILL.md#decisions-live-outside-the-repo).
3. [Check the story](#check-the-story), then run the [interview](#interview) until no decision is left assumed.
4. Write `acceptance.md` and `design.md` in `stories/<id>-<slug>/`. Add `views.md` when the story changes the UI and `tables.md` when it changes the schema. Templates: [FORMATS.md](FORMATS.md).
   - `design.md`: the modules, classes, and functions to create or change, plus endpoints, libraries, and calls to external services. It cites by id every ADR the design relies on.
   - `views.md`: screens, layout, components, navigation, and interactions.
   - `tables.md`: tables, columns, relationships, and constraints. Schema changes go only here.
5. Show the specs and wait for approval. Do not implement.

## Check the story

Before writing anything, test the story itself:

- **Value.** A story must deliver something a user or the business can see. Work with no value of its own is a task inside the story that needs it. Research is a time-boxed spike inside that story, and it ends in a decision. A story that won't fit in one implement session is an epic: propose how to split it.
- **Who.** Name the roles that use the feature. A story written for one role often hides the needs of another.
- **Each requirement** must be correct, unambiguous, complete, consistent with the other requirements and the specs, verifiable, and prioritized. Words like "fast", "friendly", or "intuitive" become a number or a concrete behavior. A sentence that mixes "and" with "or" gets rewritten so it has only one reading.
- **Boundaries.** For every limit, confirm with the user which side is inclusive: "up to 3" can mean `< 3` or `<= 3`. Requirement bugs come from guessing these.
- **Dependencies.** When the story depends on one that isn't built yet, keep the priority the user set. The design stubs the missing part, for example with fixed data, rather than reordering the backlog.

## Acceptance criteria

- **Normal Case** covers expected use. **Edge Cases** cover invalid input, failures, empty and maximum states, and every boundary.
- For each input, list its classes of equivalent values, then take one value per class plus the values at and next to each boundary. A month field gives the classes below 1, 1 to 12, and above 12, plus the values 0, 1, 12, and 13.
- Every criterion must be checkable by a test or by one concrete manual step.
- What isn't in `acceptance.md` is not built. Ideas that come up along the way go into the report as candidate stories.

## Interview

Ask only about choices that would change the acceptance criteria, a contract, a schema, or an ADR. Missing content that blocks nothing becomes one of the global placeholders (`Lorem ipsum` for text, `XPTO` for a name, `[XXX]` for a value), and the report lists each one. Map those choices as a tree, in which each decision branches into the ones that depend on it.

- Each round, ask at most 5 questions whose prerequisites are already settled, the most blocking first.
- Number the questions and give your recommended answer for each, worded so that "yes" accepts it.
- After each answer, recompute what can be asked next.
- Facts that the code, the issue, or `decisions.md` can answer are yours to find, never the user's.
- A design that contradicts an accepted ADR is a question for the user, never a silent choice.
- When two names refer to one concept, or one name to two concepts, ask which name to keep. Record the answer in `glossary.md`, creating the file the first time it's needed.

Stop when nothing is left assumed. Skip the interview when the story and the specs already settle everything.
