---
name: legacy-change
description: Change code that has no tests, or that nobody understands, without breaking what it does today. Use when the user asks to modify, fix, extend, or replace legacy code or code without tests, or to rewrite a legacy system or extract a service from it.
argument-hint: "[area or change]"
---

# Legacy Change

In legacy code, current behavior *is* the spec, and nothing guards it. Pin existing behavior before editing, add new logic beside rather than inside it, and replace it incrementally.

## 1. Pin today's behavior

Before editing a line, write characterization tests against unchanged code and confirm they pass. Isolate clocks, randomness, network, and database writes first so tests stay deterministic and touch no real state. Target the closest stable entry point covering the code you will touch. Characterization tests assert what the code actually does today, bugs included. Reuse existing tests when they already cover that behavior.

- **With a unit seam:** call the code directly with inputs covering every branch you will touch.
- **Without one:** test end-to-end via CLI, HTTP, or full script execution.
- **Batch jobs and reports:** run saved inputs and diff against stored baseline output. Normalize only incidental noise (timestamps, IDs) and keep side effects (files written, rows changed) in the diff.

For an approved bug fix, the new test must fail on unchanged code and pass after the fix.

Keep suspected bugs pinned as they are; list them for the user and change them only if approved.

Document any business rules you uncover, especially odd ones, in `docs/specs/` if present, otherwise in the PR body. Ask before changing any rule that looks wrong.

## 2. Add beside, not inside

- **Sprout:** place new logic in a new, tested function and add a single call site in the legacy code.
- **Wrap:** when new logic runs before or after a legacy routine, wrap the call in a new function instead of editing the routine.
- Edit legacy internals only once tests pin them.

## 3. Replace through a seam

1. Put one interface in front of the old implementation and route all callers through it.
2. Build and test the new implementation behind that interface.
3. Migrate callers in small steps, keeping characterization tests green after each.
4. Delete the old implementation, and remove the seam once only one implementation remains.

For high-risk swaps, propose a shadow run to the user. Serve the old result, run the new implementation with isolated side effects, and swallow its errors so callers never see them. Log mismatches against agreed cases and tolerances. If side effects cannot be isolated, replay recorded inputs against throwaway state. Agree on rollback routing with the user before switching.

When two copies of the same logic exist, have one delegate to the other and verify tests pass, then point callers to the survivor and delete the delegate.

## 4. Never rewrite in one go

- Replace piece by piece with old and new running side by side until nothing calls the old code.
- Before extracting a module or service, list every legacy file it depends on and every legacy file depending on it. If either list is long, untangle first with `untangle-codebase`.
- List every table the extracted part reads or writes and choose a strategy for each: move it, split columns, access via legacy API, or replicate read-only.
- To avoid callbacks into legacy code, pass required data upfront in the request and copy small pure utilities instead of calling across the boundary.

## 5. Done when

- Characterization and new tests pass via the user's normal test command.
- Every step leaves a diff small enough for human review.
- The report lists pinned suspected bugs, uncovered business rules, and any remaining temporary seams or delegates.
