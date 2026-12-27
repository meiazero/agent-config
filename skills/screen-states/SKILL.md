---
name: screen-states
description: List every state a screen can be in, get the list approved, then draw each one. Use when the user asks to design or redesign a screen, flow, or component, to cover all states or find missing ones, or before handing a screen to code.
---

# Screen states

## Overview

Design every state a screen can reach, not only the happy path. **List all states first, get approval, then draw.**

## When to use

- Designing or redesigning a screen, flow, or component.
- "Cover all the states", "what are we missing?", "is this ready for dev?"
- Mocks showing only one tidy case (three short items, everything loaded).

## When NOT to use

- Small tweaks ("make the button 2px taller", "fix this typo"): make the edit and stop.
- Pure copy edits or general design questions.

## Before you start

0. Read `DESIGN.md` at the project root if present (never require one).
1. Inspect the design system and existing screens; reuse their empty states, banners, and loaders rather than inventing new ones.
2. Pick an adapter in `references/adapters/`: `figma.md` for Figma, `html.md` otherwise (HTML/CSS or app code). If working only from an image, note that values are estimates.
3. Clarify the screen's job: who uses it, what they came to do, and the single next action.

## Steps

1. **List every state.** Walk all five groups in [state-catalog.md](references/state-catalog.md) (Data, System, Activity, People, Interaction) and mark each:
   - **applies** (one-line description of what renders);
   - **doesn't apply** (with reason);
   - **open question** for the user.

   **Stop and wait for approval** before drawing, unless `ship` is running: then record the list in the issue or PR and continue.
2. **Draw the main state** with realistic, messy data (long names, many items, mixed statuses), building and inspecting one section at a time.
3. **Draw all other applicable states:**
   - Full-screen changes (empty, offline, failed load) → full board.
   - Localized changes (failed row, saving button, stale banner) → state sheet showing only the changed parts.
4. **Verify every state:**
   - Confirm it offers a next action and states who acts.
   - Confirm widths and heights stay stable across transitions (no layout shift).
5. **Name and order boards** per [naming-and-sheets.md](references/naming-and-sheets.md): `<number> · <screen> · <state>`. Put the main state first, other states next, sheets last, with a cover note leading each row.
6. **Self-check.** Run `design-critique` in self-check mode on every board and reconcile against the approved list. If you cannot render, state which boards went unchecked.

## Rules

| Rule | Why |
|---|---|
| Assume multi-user concurrency | "Already done by someone else" and "changed while viewing" happen daily |
| Share one empty-state pattern product-wide | Bespoke empty states drift and multiply maintenance |
| App-wide issues → top banner; item issues → inline | Don't shout globally about a single row |

## Done when

Every catalog item is drawn, marked "doesn't apply" with a reason, or listed as an open question. Boards are named and ordered. Every board is visually checked or explicitly marked unchecked.

## Red flags: stop and go back to step 1

- Every name in the mock fits on one line.
- The design never mentions a second person.
