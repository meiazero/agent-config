---
name: prototype
description: Prototype UI variations behind a picker. Use when the user asks for UI variations, options, alternatives, or prototypes, or rejects a design and asks to rethink it.
---

# Prototyping Variants

Build genuinely distinct versions of one UI piece ("a toast", "the pricing card", "a hold-to-delete button") behind a live visual picker so the user can compare and choose. Out of scope: building one committed animation (`animate`), sweeping for missing motion (`find-animation-opportunities`), and auditing existing motion (`review-animations`). If invoked without a target, ask one short question naming the UI piece to explore.

## Operating Posture

Optimize for **divergence**: three tints of one idea waste the picker. Every variant must represent a distinct, shippable direction.

Hold every variant to Emil Kowalski's motion bar ([STANDARDS.md](../review-animations/STANDARDS.md): `ease-out` entrances, never `ease-in`, sub-300ms UI except modals/drawers/sheets/toasts, proper `transform-origin`, `transform`/`opacity` preferred except clip-path and measured-height accordions, reduced motion). Sloppy execution biases the comparison.

## Hard Rules

1. **Keep production untouched during exploration.** Build everything in an isolated prototype surface (Phase 4); integrate only the chosen winner in Phase 6.
2. **Diverge on a named axis** (layout, density, personality, motion, interaction model). State each variant's axis before building; sharing product tokens is expected so variants look native.
3. **Build every variant at full fidelity.** Working interactions, real motion, and realistic product-shaped data across every variant. No lorem ipsum, no dead buttons, no rough sketches next to polished favorites. Use the same data at the same fidelity in every variant.
4. **Keep the picker neutral chrome.** Copy markup, styles, and wiring from [PICKER.md](PICKER.md) verbatim; never restyle it to match the project.
5. **Delete the prototype surface after promotion** unless the user asks to keep it.

## Workflow

### Phase 1: Scope

One thing per run. If the description spans multiple components ("the dashboard"), narrow it: pick the single highest-leverage piece, say which and why, and offer the rest as follow-up runs. Restate the brief in one sentence: what the thing is, where it will live, what it must do. When the request is only "make it better" or says the user dislikes the current design, name the problem you see and stop to confirm it before building.

### Phase 2: Recon

Before designing anything, map the ground the variants must stand on:

- **Stack**: framework, styling system (Tailwind, CSS modules, vanilla), motion library if any.
- **Tokens**: colors, radii, spacing, fonts, easing/duration variables. Variants use these. Every variant should look like it could ship in this product tomorrow.
- **Personality**: playful consumer app or crisp dashboard? This bounds how far the boldest variant may go.
- **Context**: where the piece renders: against what background, beside what neighbors, at what sizes.

If there is no project (empty directory, or the user is just exploring), skip to the standalone branch in Phase 4. Choose a restrained default look: neutral grays, one accent, system font stack.

### Phase 3: Choose directions

Default **3 variants**; up to 5 when the user asks or the design space is genuinely wide. More than 5 dilutes the comparison.

Before writing any code, list the set: a name and an axis for each. Names describe the direction ("Quiet", "Editorial", "Playful", "Dense"), never "Option A/B/C". If two proposed directions would differ only in accent color or copy, they are one direction; replace one with a real alternative (different layout, different interaction model, different motion story). Theme, typeface, and corner radius are not axes either, unless the user asks for visual styles. Make one variant deliberately bolder, so the set covers more than safe tweaks.

**Completion criterion:** every variant has a name and a stated axis, and no two variants share an axis position.

### Phase 4: Build the picker harness

Two branches, by what exists:

- **In a project with a dev server**: an isolated route or page (`/prototypes/<slug>`, or the framework's equivalent), one file per variant plus a small harness file. Nothing imports from the prototype surface into production code.
- **No project / static context**: a single self-contained HTML file (inline CSS/JS) the user can open directly in a browser.

The picker's markup, styles, keyboard wiring, and placement come from [PICKER.md](PICKER.md), verbatim. Load it now and build exactly that. Beyond the picker itself, the harness must render **one variant at a time, full size, in realistic surrounding context**. A toast needs a page behind it, a card needs siblings, a button needs a form. Side-by-side thumbnails distort spacing and scale; never judge UI at postage-stamp size. When the piece already exists, its current version is the first picker entry, named "Current", so every variant is judged against what ships today. Current is the baseline: it needs no axis and does not count toward the variant limit. Switching is **instant**: flipping is a 100+/session action, so by the frequency rule the variant swap gets no animation.

### Phase 5: Verify and hand off

Never start a dev server yourself: open the harness against the one already running, or open the standalone HTML file. If no server is running, print the command for the user. With browser tooling, confirm every variant renders, every interaction responds, and the console is clean. Flip through all of them yourself before showing the user.

Exercise each variant's **full cycle**, not just its first run: trigger the action, reach the end state, then undo/reset/restore and trigger it again. A hold-to-delete that works once but can't start again after Restore is a broken variant. Also fire it rapidly twice in a row. Switch variants mid-animation too, to confirm nothing leaks state across runs. If browser tooling is available, screenshot each variant.

Then present your recommendation first, one sentence tied to the brief, then the set, and **stop, because the choice belongs to the user**:

| # | Variant | Axis | When it's the right choice | Its cost |
| --- | --- | --- | --- | --- |
| 1 | Quiet | Minimal motion, borders over shadows | The product is a daily-use tool | Least memorable |
| 2 | Editorial | Large type, generous whitespace | The moment deserves weight | Eats vertical space |

Close with where the picker is running (URL or file path) and the keys to flip.

**Completion criterion:** every variant is reachable from the picker and behaves correctly; no console errors; the table names each variant's tradeoff honestly.

### Phase 6: Promote on selection

When the user picks: integrate that variant where it belongs, following the project's existing conventions (file layout, naming, token usage). Then run `review-animations` on the integrated code (performance gate first, then the craft review) and fix every Block before calling it done. Then delete the prototype surface per Hard Rule 5. If the user instead wants another round, keep the harness and run Phase 3 again, diverging *around* the direction they gravitated to. If they reject every variant, their reason is new information about the problem: restate the brief with it and diverge again, never tweak the rejected set.

**Completion criterion:** the winner renders and responds in its production location on the project's tokens. The project's checks pass. The prototype surface is deleted (or kept on request) with nothing importing from it.

## Invocation Variants

| Invocation | Behavior |
| --- | --- |
| `<description>` | Full workflow: scope → recon → 3 variants → picker → wait for choice |
| `<description> x5` | Same, with that many variants (capped at 5) |
| `riff <variant>` | New round: keep the harness, generate a fresh set diverging around the named variant's direction |
| `keep <variant>` | Promote that variant into the codebase and delete the prototype surface |
| `keep <variant>, leave the picker` | Promote, but keep the prototype surface around |

## Tone

Sell each variant honestly: one line on when it wins, one on what it costs. Keep the table neutral and put the recommendation above it, with a reason rooted in the product's personality and frequency of use, not aesthetics alone. Withholding a recommendation isn't neutral, it hands the work back. If two variants converged while you built them, cut one and say so: a picker with two truly distinct directions beats one padded to three.
