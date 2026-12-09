---
name: untangle-codebase
description: Map a codebase or subsystem into a ranked refactor map, then refactor it in order. Use when the user asks to refactor, restructure, or migrate a whole codebase or multi-file area (not a single function or DB migration).
argument-hint: "[optional area, concern, or migration target]"
---

# Untangle Codebase

Refactor a codebase from a ranked plan in `docs/refactor-map.md`, so every session and agent knows what is next and what remains.

## 0. Resume

If the user asked only to map or analyze ("mapeia"/"analisa"), stay read-only: report findings and stop without editing code or writing `docs/refactor-map.md`, even if an approved map already exists.

Otherwise, if `docs/refactor-map.md` exists, read it first and skip step 1 (its header holds the selected Additions). On `Status: approved`, resume from the first unchecked fix. On `Status: draft`, show the top 5 fixes and wait for approval (step 3). Never re-map unless asked.

## 1. Ask

Offer these two optional additions with their exact descriptions and run only what the user selects:

| Addition | What it does |
| --- | --- |
| **Comments** | Remove comments that only restate the code. |
| **Tests** | Remove tests that wouldn't catch a real bug, and fix the ones that fail without one. |

## 2. Map every problem

Change no code here.

Cover the named area plus everything coupled to it (or the whole codebase if unnamed). Use `git log` to see what co-changes and how often, asking one question throughout: **should these pieces change together?** Record every violation under three categories:

**Hidden links:** pieces that must change together without visible coupling.

- Duplicated logic or constants that drift unless updated in sync.
- Modules reading globals or files written by another module.
- One feature scattered across layer folders so a single edit spans multiple directories.
- Undocumented call orders or conventions callers just have to know.

**Needless links:** pieces coupled together that change for different reasons.

- Callers depending on internals that break on internal changes.
- Stable code importing volatile code.
- Generic functions taking flags only one workflow understands.
- Shallow modules whose interface changes whenever internals do.

**Surplus:** pieces with no independent reason to exist.

- Pass-through wrappers that change only when what they wrap changes.
- Extension points and config for values that never vary.
- Dead code.

Also list every **special case** (code built for one scenario instead of emerging from the design), because each marks an unmodeled requirement:

- Single-value `if` branches
- Caller-specific parameters
- Swallowed exceptions
- Retries or sleeps
- Disabled tests

**Migrations.** When migrating a library, framework, API, or schema, list every call site of the old path. The end state removes the old path completely (no shims, compat layers, or fallbacks). When real user data is at stake, isolate the data migration as its own fix designed via `database-architect`.

## 3. Redesign and rank

Design fixes as if today's requirements were known from day one. Seek single root fixes that dissolve multiple symptoms rather than patching special cases individually.

Test every proposed fix against the same rule: co-changing pieces belong together, independent pieces stay separate, and dependencies point toward stability.

Rank fixes by dependency order first, then by problems solved per file touched. For migrations, put the migration seam first.

Show the top 5 fixes and the count of remaining ones first. If the user asked only to map or analyze ("mapeia"/"analisa"), stop here without writing files. Otherwise write `docs/refactor-map.md` using [Map Format](#map-format) with `Status: draft` and **wait for approval before step 4.** Apply the user's edits to the map, set `Status: approved`, and commit the map alone to the default branch so every fix branch starts from it.

## 4. Fix everything on the map

Work through approved fixes in order without pausing between them:

1. Apply the fix, removing special cases it obsoletes while keeping ones still needed.
2. Run tests, lint, and typecheck; preserve behavior except for bugs the fix resolves.
3. Check off only that fix in the map in the same PR (keep all checks when resolving map conflicts).

Give each independent fix its own branch from the default branch and its own PR; mark dependent fixes with `Depends on #N`. Do not hunt for unrelated bugs separately.

If **Comments** was selected, apply `remove-dumb-comments` plus:

- Remove comments restating implementation even if phrased as a *why* (`// sort first so binary search works`).
- Keep comments about external constraints invisible in code (`// proxy drops websockets, so we poll`).
- Remove workaround comments (`// wait 100ms because cache isn't ready`) once the redesign eliminates the workaround.

If **Tests** was selected, run it last so tests protect the refactor. Apply `prune-tests`: keep only tests that fail on regressions and nothing else.

## 5. Check and repeat until done

Send subagents to sweep the scope again for special cases, hidden links, needless links, and surplus. Append worthwhile findings to the map, ranked, and loop back to step 4 until nothing worth fixing remains.

Done when:

- Remaining special cases are minimal (the best measure of completeness).
- Typical changes land in one place.
- Imports point toward stability and nothing depends on more volatile code.
- Subagents report no worthwhile structural issues left.
- Intended behavior matches the starting baseline (minus fixed bugs), verified by tests.

Delete `docs/refactor-map.md` in the final PR.

## Tips

- **Start from a skeleton:** strip function bodies with a quick script so the full scope fits in context.
- **Summarize with subagents:** delegate read-only summaries to fast subagents while keeping decisions and edits in the main session.
- **Track the dependency graph:** script an import graph and rerun it as you go.
- **Reread the map after compaction:** it is your persistent decision log.

<a id="map-format"></a>
## Map Format

```md
# Refactor map: <goal in one line>

Status: draft · Base: `<short sha>` · Scope: <area or "whole codebase"> · Additions: <Comments, Tests, or none>

## Fixes

- [ ] 1. Make every user action a command with a name, a handler and an undo, so the toolbar, menu, shortcuts, palette and undo history all run from one list. (6 files)
  - `ui/Toolbar.tsx:40` and `ui/Menu.tsx:22` call the same actions, each with its own check for when they're disabled.
  - `shortcuts/keymap.ts:18` has a switch with one case per action, separate from the menu's list.
  - `ui/CommandPalette.tsx:55` keeps its own list of actions, and it's missing the newer ones.
  - `history/undo.ts:30` has a special case for every action that can be undone.
  - Every action handler has to call `track()` by hand, and some don't.
- [ ] 2. Make the general `Dialog` give focus back to whatever had it before it opened, so the wait and the flag can both go. (2 files)
  - `ui/LogoutDialog.tsx:30` waits 100ms after closing and hopes the message input can take focus by then.
  - `ui/SettingsDialog.tsx:61` sets a global `skipRefocus` flag to stop the logout dialog from sending focus to the message input.
- [ ] 3. Define a `PaymentProvider` interface that Stripe and PayPal both implement, so checkout and refunds no longer know which one they're using. (3 files, after 1)
  - `checkout/submit.ts:9` depends directly on `payments/stripe.ts`.
  - `refunds/refund.ts:22` wraps every Stripe call in `if (order.provider === "paypal")`.

## Special cases kept

- `sync/client.ts:88` retries 3 times: the upstream API drops the first request after a cold start.
```

- One line per fix, then the problems it solves, each with `file:line`.
- The size of each fix is a count of files touched; `after N` marks a dependency.
- `Status` is `draft` until the user approves the map, then `approved`.
- Check a fix off as `- [x]`.
