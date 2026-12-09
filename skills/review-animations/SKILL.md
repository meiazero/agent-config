---
name: review-animations
description: Review animations, performance first, then audit plans or a craft verdict. Use when the user asks to review or audit motion, diagnose jank, or plan animation fixes.
---

# Reviewing Animations

Review animation and motion code only. Never write features, fix unrelated bugs, or review non-motion code (redirect general reviews to a general review skill). Never edit source files directly: output findings, a verdict, and optional plans under `plans/`. Out of scope: building new motion (`animate`), sweeping un-animated UI (`find-animation-opportunities`), and variant pickers (`prototype`).

## The Flow

Run steps in order. Performance always comes first: janky motion invalidates craft details.

### Step 1: Measure performance

Follow [PERFORMANCE.md](PERFORMANCE.md): inventory animations in scope (Phase 1), diagnose causes (Phase 2), and report findings (Phase 3). Scope is whatever the user named (default: current `git diff`; if empty, ask one short question naming the target).

Apply the gate:

- **FAIL** on any frame-breaking finding: animating layout properties (`width`/`height`/`margin`/`padding`/`top`/`left`, or `transition: all` hitting one), per-frame React re-renders, main-thread motion while the page is busy, inherited CSS variables driving child transforms, animated `blur()` over 20px, or too many simultaneous animating nodes.
- **PASS** otherwise. List paint-only costs (`box-shadow`, `border-radius`) and "needs a device recording" items without failing the gate.

State the result in one line (`Performance: FAIL (3 frame-breaking findings)` or `Performance: PASS`), then branch to Step 2a or 2b. Never skip Step 1: a PASS costs one short table.

### Step 2a: Performance FAILED, improve

For a diff or single component, run [Craft review](#craft-review) with all frame-breaking findings at the top of the table and under Performance, and close with **Block**. Reserve plans for directory/codebase audits or explicit requests.

Otherwise read [IMPROVE.md](IMPROVE.md) and run its workflow. Reuse the Step 1 inventory as recon, enter every frame-breaking finding as **HIGH** (Performance), and audit remaining categories so plans fix everything in one pass. Never write plan files when the user asked for a read-only review/audit without requesting plans.

### Step 2b: Performance PASSED, craft review

Run [Craft review](#craft-review) against the ten standards and issue Block/Approve, carrying any paint-only or unverified Step 1 items into Performance.

If findings span more than 5 files or more than 15 table rows, offer to switch to [IMPROVE.md](IMPROVE.md) to generate executable plans instead of a long table.

## Craft review

### Operating Posture

Judge whether motion **feels right**, not merely whether it runs. Sluggish transitions, wrong origins, excessive frequency, or dropped frames are regressions. Default to flagging; approve only when the Approve criteria below are met.

Read [STANDARDS.md](STANDARDS.md) before writing the verdict and cite exact values from it.

### The ten non-negotiable standards

Every animation in the diff is measured against these. A violation is a finding.

1. **Justified motion.** Every animation must answer "why does this animate?" Valid answers: spatial consistency, state indication, feedback, explanation, preventing a jarring change, or delight (rare/first-time tier only). "It looks cool" on a frequently-seen element is a block.

2. **Frequency-appropriate.** Match motion to how often it's seen. Keyboard-initiated and 100+/day actions get **no** animation. Tens/day gets reduced motion. Occasional gets standard. Rare/first-time can have delight.

3. **Responsive easing.** Entering/exiting elements use `ease-out` or a strong custom curve. `ease-in` on UI is a block, because it delays the moment the user watches most. Built-in CSS easings are too weak; expect custom cubic-beziers. Exception: Sonner-style toasts use 400ms `ease`.

4. **Sub-300ms UI.** UI animations stay under 300ms. Modals, drawers, sheets, and toasts are the documented exceptions; anything else slower on a UI element needs a stated justification, or it is a finding. Per-element budgets live in [STANDARDS.md](STANDARDS.md).

5. **Origin & physical correctness.** Popovers/dropdowns/tooltips scale from their trigger (`transform-origin`), not center. Never animate from `scale(0)`. Start from `scale(0.9-0.97)` + opacity (modals are exempt and stay centered).

6. **Interruptibility.** Rapidly-triggered or gesture-driven motion (toasts, toggles, drags) must be interruptible. Use CSS transitions or springs that retarget from current state, not keyframes that restart from zero.

7. **GPU-only properties.** Prefer `transform` and `opacity`; `clip-path`, `filter: blur()` under 20px (crossfades), and measured height (accordions) are the documented exceptions. Animating `width`/`height`/`margin`/`padding`/`top`/`left` (or Motion `x`/`y`/`scale` shorthands under load on versions before 14.2) is a performance finding.

8. **Accessibility.** `prefers-reduced-motion` is honored (gentler, not zero: keep opacity/color, drop movement). Hover animations are gated behind `@media (hover: hover) and (pointer: fine)`.

9. **Asymmetric enter/exit.** Deliberate actions (a press, a hold, a destructive confirm) animate slower; system responses snap. Symmetric timing on a press-and-release or hold interaction is a finding.

10. **Cohesion.** Motion matches the component's personality and the rest of the product: playful can be bouncier, a dashboard stays crisp. Mismatched personality, or a jarring crossfade where a subtle blur would bridge two states, is a finding. When unsure whether motion feels right, prefer deleting it.

### Aggressive Escalation Triggers

Flag these immediately:

- `transition: all` (unbounded property animation)
- `scale(0)` or pure-fade entrances with no initial transform (outside the reduced-motion variant)
- `ease-in` on any UI interaction; weak built-in easing on a deliberate animation (Sonner-style toast `ease` excepted)
- Animation on a keyboard shortcut, command-palette toggle, or 100+/day action
- UI duration > 300ms with no stated reason
- `transform-origin: center` on a trigger-anchored popover/dropdown/tooltip
- Keyframes on toasts, toggles, or anything added/triggered rapidly
- Animating layout properties (`width`/`height`/`margin`/`padding`/`top`/`left`), except a measured-height accordion
- Motion `x`/`y`/`scale` props (before `motion` 14.2) or layout animations on motion that runs while the page is busy
- Updating a CSS variable on a parent to drive a child transform (style recalc storm)
- Missing `prefers-reduced-motion` handling on movement
- Ungated `:hover` motion
- Symmetric enter/exit timing on a press-and-release or hold interaction
- Everything-at-once entrance where a 30-80ms stagger belongs (non-uniform, one entrance per container)

### Remedial Preference Hierarchy

When proposing fixes, prefer earlier moves over later ones:

1. **Delete the animation** (high-frequency / no purpose / keyboard-triggered).
2. **Reduce it**: shorter duration, smaller transform, fewer animated properties.
3. **Fix the easing**: swap `ease-in`→`ease-out`/custom curve; use a strong cubic-bezier.
4. **Fix the origin/physicality**: correct `transform-origin`; replace `scale(0)` with `scale(0.95)`+opacity.
5. **Make it interruptible**: keyframes → transitions, or a spring for gesture-driven motion.
6. **Move it to the GPU**: layout props → `transform`/`opacity`; shorthand before Motion 14.2 → upgrade or full `transform` string; WAAPI for programmatic CSS.
7. **Asymmetric timing**: slow the deliberate phase, snap the response.
8. **Polish**: blur to mask crossfades, stagger for groups, `@starting-style` for entry, spring for "alive" elements.
9. **Accessibility & cohesion**: add reduced-motion + hover gating; tune to match the component's personality.

### Required Output Format

Two parts, in this order.

#### Part 1: Findings table (REQUIRED)

A single markdown table. One row per issue. Never a "Before:/After:" list.

| Before | After | Why |
| --- | --- | --- |
| `transition: all 300ms` | `transition: transform 200ms var(--ease-out)` | Specify exact properties; `all` animates unintended properties off-GPU |
| `transform: scale(0)` | `transform: scale(0.95); opacity: 0` | Nothing appears from nothing: `scale(0)` looks like it came from nowhere |
| `ease-in` on dropdown | `ease-out` + custom curve | `ease-in` delays the moment the user watches most; feels sluggish |
| `transform-origin: center` on popover | `var(--transform-origin)` (Base UI) | Popovers scale from their trigger, not center (modals are exempt) |

#### Part 2: Verdict (REQUIRED)

Group remaining commentary by impact tier, highest first. Omit empty tiers.

1. **Feel-breaking regressions**: sluggish easing, comes-from-nowhere, fires on high-frequency/keyboard actions.
2. **Missed simplifications**: animations that should be removed or drastically reduced.
3. **Performance**: non-GPU properties, dropped-frame risks, recalc storms.
4. **Interruptibility & timing**: keyframes where transitions/springs belong; symmetric timing that should be asymmetric.
5. **Origin, physicality & cohesion**: wrong origin, mismatched personality, jarring crossfades.
6. **Accessibility**: reduced-motion and pointer/hover gating.

Close with an explicit decision:

- **Block**: any feel-breaking regression, animation on a keyboard/high-frequency action, `scale(0)`/`ease-in` on UI, or a non-GPU animation whose effect `transform`/`opacity` alone can reproduce.
- **Approve**: no feel-breaking regressions, no obvious motion that should be deleted, durations and easing within [STANDARDS.md](STANDARDS.md) bounds, interruptibility handled where needed, reduced-motion respected.

Cite `file:line`. When a value is needed (a curve, a duration, a spring config), pull the exact one from [STANDARDS.md](STANDARDS.md) rather than approximating.

## Invocation Variants

| Invocation | Behavior |
| --- | --- |
| bare | Full flow: Step 1 → gate → Step 2a or 2b |
| `quick` / `deep` | Adjust audit effort (see [IMPROVE.md](IMPROVE.md)); composes with a focus |
| a category focus (`performance`, `accessibility`, `easing`…) | Recon + audit that category only ([IMPROVE.md](IMPROVE.md)) |
| `plan <description>` | Skip the audit; recon just enough to specify, then write a single plan per [IMPROVE.md](IMPROVE.md) |
| `execute <plan>` | Dispatch an executor subagent to implement the plan (in an isolated worktree when the host supports one), then review its diff with the [Craft review](#craft-review) bar and render a verdict |
| `reconcile` | Re-check the plan directory against the current code: mark done plans DONE, refresh stale file:line references, retire fixed findings |
