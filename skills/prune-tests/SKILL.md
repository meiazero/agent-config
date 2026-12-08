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

Keep a test only if it guards intended behavior: it should change only when behavior changes, and fail only on regressions.

Prune duplicates when another test already guards the same behavior.

## What Goes

Prune tests coupled to:

**The past:** guards removed code that can never regress.

- Asserting a removed feature stays gone.
- Asserting a moved module is absent from its old path.

**Nothing:** no production change can break it.

- Testing platform guarantees (a `<button>` renders, a click fires).
- Mocking the unit under test and asserting the mock's return value.
- Re-checking what the type system already enforces.

**The implementation:** breaks on refactors without behavioral change.

- Deriving expected values with the same formula as production code.
- Asserting private state, internal call order, or which helper ran.

When unsure, keep it. A missing test costs more than a redundant one.

## Workflow

1. Resolve limit and path (default: 10, whole repo).
2. Run tests, lint, and typecheck once to establish a baseline.
3. Scan test files, skipping generated output, vendored dependencies, and fixtures.
4. Rank candidates weakest to strongest.
5. Show the table below and ask whether to apply all recommendations (see Feedback).
6. If yes, apply every `Delete` and `Rewrite`. If no, ask `Delete`, `Rewrite`, or `Keep` per test by test name, not path.
7. Apply approved actions:
   - `Delete`: remove the test.
   - `Rewrite`: test the underlying behavior instead of implementation details.
   - Delete production code that existed solely for removed tests.
8. Re-run tests, lint, and typecheck; fix any breakage so results match baseline minus pruned tests.

Delegate the read-only scan to a fast, low-reasoning subagent when available (requesting at most the limit with exact path, line, test name, and assertions); otherwise search directly.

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
