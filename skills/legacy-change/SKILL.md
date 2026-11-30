---
name: legacy-change
description: Change code that has no tests, or that nobody understands, without breaking what it does today. Use when the user asks to modify, fix, extend, or replace legacy code or code without tests, or to rewrite a legacy system or extract a service from it.
argument-hint: "[area or change]"
---

# Legacy Change

In legacy code the behavior is the spec, and nothing checks it. Pin what the code does before changing it, add new logic beside it rather than inside it, and replace it in steps.

## 1. Pin today's behavior

Before any edit, write characterization tests against the unchanged code, and run them to see them pass before changing a line. Isolate the clock, randomness, network, and database writes first, so the tests neither flake nor touch real state. Aim them at the closest stable entry point that exposes the behavior you will touch. A characterization test asserts what the code does now, wrong or not. Reuse an existing test when it already covers that behavior.

- **With a unit seam:** call the code directly with inputs that cover each branch you are about to touch.
- **Without one:** test end to end, through the CLI, an HTTP call, or a whole script.
- **Batch jobs and reports:** run saved inputs and diff the output against a stored copy of today's output. Normalize only incidental noise such as timestamps and ids, and keep side effects such as files written and rows changed in the comparison.

For an approved bug fix, the new expectation must fail on the unchanged code and pass after the fix.

A result that looks like a bug stays pinned as it is. List it for the user, and change it only if they say so.

Write down the business rules you find along the way, especially the odd ones. Use `docs/specs/` when the repo has it, the PR body otherwise. Ask the user before touching one that looks wrong.

## 2. Add beside, not inside

- **Sprout:** new logic goes into a new, tested function, and the legacy code gains a single line that calls it.
- **Wrap:** when the new logic runs before or after a legacy routine, put a new function around the call instead of editing the routine.
- Edit legacy internals only once tests pin them.

## 3. Replace through a seam

1. Put one interface in front of the old implementation, and make every caller go through it.
2. Build the new implementation behind the same interface, with its own tests.
3. Switch the callers over in small steps, with the characterization tests green after each one.
4. Delete the old implementation. Delete the seam too when one implementation is left, since it was only scaffolding.

For a high-risk swap, propose a comparison run to the user. Serve the old result, run the new implementation with its side effects isolated, catch its errors so callers never see them, and log every mismatch against cases and tolerances agreed with the user. When the side effects can't be isolated, replay recorded inputs against throwaway state instead. Before switching, agree on how to route back to the old implementation if the rollout fails.

When two copies of the same logic exist, make one delegate to the other and run the tests. Then point the callers at the survivor and delete the delegate.

## 4. Never rewrite in one go

- Replace the system piece by piece, with old and new running side by side, until nothing calls the old part.
- Before extracting a module or service, list the legacy files it uses and the legacy files that use it. When either list is long, untangle that area first with the `untangle-codebase` skill.
- Also list every table the extracted part reads or writes, and decide for each: move it to the new part, split its columns, reach it through a legacy API, or replicate it read-only.
- To cut calls from the extracted part back into legacy code, send the data it needs in the request up front, and copy small pure utilities instead of calling them across the boundary.

## 5. Done when

- The characterization tests and the new tests pass, run the way the user runs them.
- Every step left a diff small enough for a person to review.
- The report lists the pinned behaviors that look like bugs, the business rules found, and every temporary seam or delegate still in place.
