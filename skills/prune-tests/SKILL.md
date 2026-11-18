---
name: prune-tests
description: Flag tests that guard no behavior, then prune the approved ones. Use when the user asks to prune, clean up, or trim tests, or to remove useless or redundant tests.
argument-hint: "[number | all] [optional path]"
---

# Prune Tests

Flag every test that guards no behavior. The user chooses which flagged tests to prune.

## Invocation

| Command | Behavior |
|---|---|
| `/prune-tests` | Find the 10 weakest tests. |
| `/prune-tests <number>` | Find that many weakest tests. |
| `/prune-tests all` | Find every weak test. |

A path, alone or after the limit, restricts the search to that path.

## What Stays

Keep a test only if it depends on the intended behavior: it should change only when that behavior changes, and fail only when it regresses.

If another test already guards the same behavior, prune the copy.

## What Goes

Prune tests that depend on:

**The past:** it guards code that no longer exists, so it has no reason of its own to change.

- A feature was removed, and tests assert it's gone. Removed code never changes, so they can't catch a regression.
- A module was moved, and a test asserts it's absent from its old path.

**Nothing:** no change to the code can make it fail.

- It tests the platform: a `<button>` renders, or a click event fires. The browser is already tested.
- It mocks the unit under test, then asserts what the mock returns.
- It asserts what the type system already guarantees.

**The implementation:** it changes whenever the code does, even when behavior didn't.

- The expected value is derived from the same logic as the code, so a wrong result still passes.
- It asserts private state, internal call order, or which helper was invoked.

When unsure, keep it. A missing test costs more than a redundant one.

## Workflow

1. Resolve the limit and path from the invocation (default 10, whole repo).
2. Run the test suite, lint, and typecheck once; record the baseline.
3. Search test files; skip generated output, vendored dependencies, and fixtures.
4. Rank candidates from weakest to strongest.
5. Present the table below, then ask whether to apply all recommended (see Feedback).
6. If yes, treat every `Delete` and `Rewrite` item as approved. If no, ask `Delete`, `Rewrite`, or `Keep` for each, naming it by its test name, not its location.
7. Apply only the approved items:
   - `Delete`: remove the test.
   - `Rewrite`: the test also covers behavior something relies on, so rewrite it against that behavior instead.
   - Delete production code that only existed for the tests you removed.
8. Run the test suite, lint, and typecheck. Fix anything the changes broke; results must match the baseline minus the pruned tests.

Delegate the read-only search to a fast, low-reasoning subagent when one is available: request at most the limit, each with exact path, line, test name, and its assertions. Otherwise search directly.

## Required Output

Use exactly these columns:

```markdown
| Test | Depends on | Action |
|------|------------|--------|
| `legacy exporter is gone` (`export.test.ts`) | The past | *Delete.* Asserts a removed file stays removed. |
| `adds an item to the cart` (`cart.test.ts`) | The implementation | *Rewrite.* Asserts `cart._items`; check `cart.total()` instead. |
| `total includes tax` (`cart.test.ts`) | Duplicate | *Delete.* `checkout.test.ts` guards the same total. |
| `rejects an expired token` (`auth.test.ts`) | Behavior | *Keep.* Fails only if expiry checks regress. |
```

- **Test**: the test name in backticks, then its file.
- **Depends on**: `The past`, `Nothing`, `The implementation`, `Duplicate`, or `Behavior`.
- **Action**: start with `*Delete.*`, `*Rewrite.*`, or `*Keep.*`, then one short reason.

## Feedback

After presenting the table, ask:

> **Apply all recommended?**
> - Yes, apply all recommended
> - No, I want to review each test

## Example

```diff
--- a/pricing.test.ts
+++ b/pricing.test.ts
@@ rewritten: the expected value repeated the code's logic @@
 test("applies the discount", () => {
-  const price = 100;
-  expect(applyDiscount(price, 0.2)).toBe(price - price * 0.2);
+  expect(applyDiscount(100, 0.2)).toBe(80);
 });
--- a/session.test.ts
+++ b/session.test.ts
@@ deleted, with the production code that only existed for it @@
-test("clears the cache", () => {
-  _resetCacheForTests();
-  expect(_getCacheSize()).toBe(0);
-});
--- a/session.ts
+++ b/session.ts
@@ @@
-export function _resetCacheForTests() { cache.clear(); }
-export function _getCacheSize() { return cache.size; }
```
