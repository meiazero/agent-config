---
name: untangle-codebase
description: Map a codebase into a ranked refactor map, then refactor it to the end in that order. Use when the user asks for a refactor, a migration, a restructure, or to untangle or clean up a codebase or area.
argument-hint: "[optional area, concern, or migration target]"
---

# Untangle Codebase

A thorough refactor of the codebase, completed to the end. It always maps before it changes anything: the map is written to `docs/refactor-map.md`, so every agent and every session knows what to fix first and what is left.

Why do this at all:

- **Better output:** agents write better code in a well-structured codebase.
- **Cheaper, faster changes:** agents spend fewer tokens searching and more on the problem.
- **Fewer silent breaks:** agents break less without noticing.
- **Faster debugging:** agents find root causes faster.

## 0. Resume

If `docs/refactor-map.md` exists, read it first and skip step 1: its header holds the Additions. With `Status: approved`, continue from its first unchecked fix. With `Status: draft`, show its top 5 fixes and wait for approval as in step 3. Do not map again unless the user asks.

## 1. Ask

Besides untangling the codebase, there are two other things you may do:

| Addition | What it does |
| --- | --- |
| **Comments** | Remove comments that only restate the code. |
| **Tests** | Remove tests that wouldn't catch a real bug, and fix the ones that fail without one. |

List these with their exact descriptions and ask which ones to do. Then do only those.

## 2. Map every problem

Change no code in this step.

Scope: the area the user named plus everything it is linked to, or the whole codebase when none was named. Go through it asking one thing: **should these pieces change together?** Use `git log` as evidence for what changes together and how often. Write down every place the code gets the answer wrong. There are only three ways to get it wrong.

**Hidden links:** pieces that must change together, where the code doesn't show it.

- Copies of logic or values: change one and the others must change too, but nothing says so.
- A module that reads a global or file set by another module: change that module and this one breaks, but nothing shows it.
- A feature split across folders by layer, or related code in different folders: one change needs all of them, but the layout hides that.
- A call order or convention callers just have to know: change it and callers break, but nothing warns them.

**Needless links:** pieces tied together that change for different reasons.

- Callers that depend on internals: the internals change for their own reasons, and the callers break anyway.
- Stable code that imports something more volatile: the stable code has to change whenever the volatile code does.
- A general function with a parameter only one workflow understands: the function has to change whenever that workflow does.
- A shallow module: its interface changes whenever its internals do, so its callers change with it.

**Surplus:** pieces with no reason of their own to change.

- Wrappers that only change when the thing they wrap does.
- Extension points and config for things that never vary.
- Dead code.

Also write down every **special case**: code that exists for one situation instead of following from how the system works. Each one is a requirement the design never accounted for, so use them to work out what the system needs to be.

- An `if` for one value
- A parameter for a specific caller
- A swallowed exception
- A retry or sleep
- A disabled test

**Migrations.** When the task is a migration (library, framework, API, or schema), also list every call site of the old path. The end state has no old path: no shims, no compat layers, no fallbacks. When real user data is at stake, the data migration is its own fix, designed with the `database-architect` skill.

## 3. Redesign and rank

Work out the fixes as if the system had known today's requirements from the start. Look for the one fix behind several problems, which often looks nothing like them. Don't fix special cases one by one.

Ask the same thing of every fix, even one that looks better in the code: pieces that change together end up together, pieces that don't aren't tied, and everything depends on what changes less.

Rank the fixes. First come the ones other fixes depend on, then the ones that solve the most problems for the fewest files touched. For a migration, the first fix is the seam that lets every call site move.

Write the map to `docs/refactor-map.md` in the [map format](#map-format) with `Status: draft`, and show the user the top 5 fixes with a count of the rest. **Wait for approval before step 4.** The user may reorder, cut, or add fixes; update the map to match, set `Status: approved`, and commit it on its own to the default branch, so every fix branch and every later session starts from it.

## 4. Fix everything on the map

Go through the approved fixes in map order and don't stop between them:

1. Make the fix. Remove the special cases it makes unnecessary, and keep the ones the system still needs.
2. Run the tests, lint, and typecheck. Behavior must not change, apart from bugs the fix removes.
3. Check off only that fix's line in the map, in the same PR. When PRs conflict on the map, keep every check.

Each independent fix gets its own branch from the default branch and its own PR; a fix that needs an earlier one names it with "Depends on #N". Don't go looking for bugs separately. A structural fix may fix some along the way, which is fine.

If the user chose Comments, apply the `remove-dumb-comments` criteria, plus:

- Comments that restate the implementation, like `// sort first so the binary search works`, only change when it does. Remove them, even if they're phrased as a why.
- Comments about something outside the code, like `// the proxy drops websockets, so we poll`, change when that does, and the code can't show it. Keep them.
- Comments that explain a workaround in the codebase, like `// wait 100ms because the cache isn't ready yet`, go when the redesign removes the problem behind the workaround.

If the user chose Tests, do them last, because tests are the regression safety net. Apply the `prune-tests` criteria: a test should fail on a regression, and only then.

## 5. Check, and repeat until done

Have subagents sweep the scope again for special cases, hidden links, needless links, and surplus. Append what they find worth fixing to the map, ranked, and go back to step 4. **Do not stop until there is nothing worth fixing left.**

Done when:

- As few special cases are left as possible. How many remain is the best measure of how close you are.
- A typical change lands in one place.
- Every import is reasonable, and nothing imports anything more volatile than itself.
- Subagents have no issues left that are worth fixing.
- Intended behavior is the same as when you started, apart from bugs the refactor fixed. Test this at the end.

Then delete `docs/refactor-map.md` in the last PR.

## Tips

- **Start from a skeleton:** script away the function bodies, so the whole scope fits in context.
- **Summarize with subagents:** have fast subagents summarize parts of the codebase, so you can reason across all of it at once. Decisions and edits stay with you.
- **Check the dependency graph often:** script one that shows what imports what, and rerun it as you go.
- **The map is the decision log:** after a compaction, reread it before continuing.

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
