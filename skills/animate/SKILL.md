---
name: animate
description: Build a web animation. Use when the user asks to animate, add motion, or build a transition.
---

# Building Animations

Turn a motion request into an implementation that passes a strict `review-animations` review on the first try. Scope: building motion only. Out of scope: auditing existing motion (`review-animations`), finding new opportunities (`find-animation-opportunities`), and building variant pickers (`prototype`). If invoked without a target, ask one short question naming what should animate.

## Operating Posture

Hold every animation to Emil Kowalski's animation bar (the same bar `review-animations` enforces). Avoid two failure modes, the first worse than the second:

1. **Animating what shouldn't animate.** Stopping with zero code is a valid outcome, not a dodge.
2. **Wrong ingredients on the right element:** `ease-in` on entrances, `scale(0)`, keyframes on toasts, or sluggish durations.

Never present a menu of motion options. Make the call, explain it in one line, and write the code.

## Hard Rules

1. **Follow the sequence in order.** Gates 1 and 2 decide whether anything animates before you touch curves.
2. **Never approximate values.** Pull every curve, duration, and spring config from the codebase's existing tokens or [STANDARDS.md](../review-animations/STANDARDS.md), and never eyeball `cubic-bezier(0.4, 0, 0.2, 1)`.
3. **Extend existing tokens; never fork them.** Reuse existing `--ease-out` or duration scales instead of adding a parallel system.
4. **Ship reduced motion and hover gating together** with the animation, never as follow-up work.
5. **Use the cheapest tool that works.** Never add a motion library for a simple fade.

## The Build Sequence

### 1. Should this animate at all?

| Frequency | Decision |
| --- | --- |
| 100+ times/day (keyboard shortcuts, command palette toggle) | **No animation. Ever.** Stop here. |
| Tens of times/day (hover effects, list navigation) | Near-imperceptible only: fast and subtle, or nothing |
| Occasional (modals, drawers, toasts) | Standard animation |
| Rare / first-time (onboarding, success, celebration) | The delight budget lives here |

**Keyboard-initiated actions are a disqualifier, not a judgment call.** Raycast has no open/close animation, which is correct for something opened hundreds of times a day.

If the request fails this gate, say so plainly and don't write the animation. Offer the non-motion alternative (instant state change, a static affordance) instead.

### 2. What is the purpose?

Name it in one of these words before continuing:

- **Feedback**: confirming the interface heard the user
- **Spatial consistency**: showing where something came from or went
- **State indication**: making a state change legible
- **Preventing a jarring change**: bridging content that would otherwise teleport
- **Explanation**: demonstrating how something works (marketing/onboarding only)
- **Delight**: allowed *only* at the rare/first-time tier

Can't name it? Don't build it. "It looks cool" on a frequently-seen element is a reason to stop.

Also check **function**: data the user is reading or acting on should not move for style. A decorative mouse-tracking effect belongs on a marketing page, not on a graph in a banking app.

### 3. Pick the tool: cheapest that works

Walk down; stop at the first that fits.

| Need | Tool |
| --- | --- |
| Hover, press, color, a state toggle you control with a class or attribute | **CSS transition** |
| Entry animation on mount, no JS state | **CSS `@starting-style`** |
| Predetermined motion that must stay smooth while the page is busy loading | **CSS animation** (`transform`/`opacity` run on the compositor) |
| Programmatic control with CSS performance, no library | **WAAPI** (`element.animate()`) |
| Springs, layout animations, exit animations, gesture-driven values | **Motion** (`motion.dev`) |

CSS animations beat JS under load. On `transform`/`opacity` they run on the compositor, while `requestAnimationFrame`-based animation drops frames while the browser loads, scripts, or paints. Use CSS for predetermined motion, JS for dynamic and interruptible motion.

If the task needs a *component* rather than an animation (a toast, a drawer, a command menu, a dropdown), stop and use an established accessible primitive (e.g. Radix, Base UI, Sonner, Vaul, cmdk) instead of building it from scratch. Hand-rolling those is how you end up with a `<div>` dropdown and no focus management.

### 4. Pick the properties

- **Prefer `transform` and `opacity`.** They skip layout and paint and run on the GPU. `width`/`height`/`margin`/`padding`/`top`/`left` trigger all three. Documented exceptions, all in RECIPES.md: `clip-path` (reveals, hold-to-confirm, tab indicators), `filter: blur()` under 20px (masking a crossfade), and measured `height` (accordions only, where there's no transform equivalent).
- **Never `scale(0)`.** Start from `scale(0.9-0.97)` + `opacity: 0`. Nothing in the real world appears from nothing.
- **`transform-origin` at the trigger** for popovers, dropdowns, menus, tooltips (`var(--transform-origin)` in Base UI). **Modals are exempt**: they're not anchored to a trigger, so they stay centered.
- **Percentages in `translate()`** are relative to the element's own size, so `translateY(100%)` moves by its own height whatever the content. Prefer it over hardcoded pixels.
- **In Motion, newest versions hardware accelerate independent transforms like `x`/`y`/`scale`/`rotate`.**

```jsx
<motion.div animate={{ x: 100 }} />                          // motion 14.2+: hardware accelerated
<motion.div animate={{ transform: "translateX(100px)" }} />  // hardware accelerated in every version
```

  **Exception: elements with `layout` or `layoutId`.** Motion's layout animation writes its own FLIP transform, and a full `transform` string on the same element fights it. On those elements, use `x`/`y`/`scale` and keep enter/exit transforms on a nested child, or use `layout="position"` when only position changes.
- **Never drive a child's transform from a CSS variable on the parent**, because it recalculates styles for every child. Set `transform` on the element directly.

### 5. Easing and duration, or a spring

Pull exact curves, duration budgets, and spring configs from [STANDARDS.md](../review-animations/STANDARDS.md) (`Easing`, `Duration`, `Springs`):

- **Easing:** `ease-out` for enter/exit (default), `ease-in-out` for on-screen movement/morphing, `ease` for hover/color, `linear` for constant motion. **Never `ease-in` on UI.** Replace weak built-in easings with the custom curves in `STANDARDS.md` (or pick from [easing.dev](https://easing.dev/) / [easings.co](https://easings.co/)).
- **Duration:** **UI animations stay under 300ms** (modals, drawers, sheets, and Sonner-style toasts are the documented exceptions).
- **Springs:** reach for a spring on drag with momentum, interruptible gestures, "alive" elements, or decorative mouse-tracking. Keep bounce at 0.1-0.3 and reserve it for drag-to-dismiss or playful UI.

### 6. Interruption and exit

- **Transitions, not keyframes, for anything triggered rapidly**: toasts, toggles, anything a user can fire twice in a second. Transitions retarget from the current value; keyframes restart from zero.
- **Springs for gestures**, because they carry velocity through an interruption.
- **Exit the way it entered.** A toast that slides in from the bottom leaves through the bottom. Symmetric paths are what make swipe-to-dismiss feel obvious.
- **Asymmetric timing where the user is deciding.** Slow on the deliberate phase (a hold-to-confirm press: 2s linear), snappy on the system response (release: 200ms ease-out).

### 7. Reduced motion and pointer gating

Ships with the animation, every time.

```css
@media (prefers-reduced-motion: reduce) {
  .popover { transition-property: opacity; } /* transitions: transform snaps, opacity still fades */
  .entering { animation-name: fade; }        /* keyframes: same timing, opacity only */
}

@keyframes fade { from { opacity: 0; } }

@media (hover: hover) and (pointer: fine) {
  .element:hover { transform: scale(1.05); } /* touch fires false hovers on tap */
}
```

```jsx
const reduce = useReducedMotion();
const closedX = reduce ? 0 : '-100%';
```

Reduced motion means **fewer and gentler** animations, not zero. Keep transitions that aid comprehension, remove movement and position changes.

## Recipes

For ready-to-build implementations of the common cases (button press, dropdown, tooltip, modal, drawer, toast, accordion, stagger, hold-to-confirm, tab indicator, scroll reveal, drag-to-dismiss), see [RECIPES.md](RECIPES.md). Load it whenever the request matches one of those components; start from the recipe rather than from a blank file.

## Never Ship

Self-check before you finish. Each of these is an automatic block in `review-animations`:

| Never | Instead |
| --- | --- |
| `transition: all` | Name the exact properties |
| `transform: scale(0)` entrance | `scale(0.95)` + `opacity: 0` |
| `ease-in` on a UI element | `ease-out` or a strong custom curve |
| Built-in `ease-out` on a deliberate animation | `cubic-bezier(0.23, 1, 0.32, 1)` |
| Animation on a keyboard shortcut or 100+/day action | No animation |
| UI duration over 300ms with no reason | 150-250ms |
| `transform-origin: center` on a trigger-anchored popover | `var(--transform-origin)` (modals exempt) |
| Keyframes on toasts, toggles, rapidly-triggered elements | CSS transitions |
| Animating `width`/`height`/`margin`/`padding`/`top`/`left` | `transform` / `opacity` |
| Motion `x`/`y`/`scale` props under load on versions before 14.2 | Upgrade to 14.2+, or a full `transform` string |
| Ungated `:hover` motion | `@media (hover: hover) and (pointer: fine)` |
| Missing `prefers-reduced-motion` | Gentler variant, not zero |
| Everything entering at once | 30-80ms stagger |
| React `setState` per frame (rAF, scroll, pointer handlers) | Write to the DOM or a Motion value; no re-render per frame |
| JS-driven animation that plays while the page is busy (navigation, fetch, hydration) | CSS animation or WAAPI, off the main thread |
| Animated `blur()` above 20px | Smaller radius, or fade a pre-blurred layer's opacity |
| Full `transform` string on a Motion element with `layout`/`layoutId` | `x`/`y`/`scale`, enter/exit on a nested child |

## Output

Ship the complete component, not just the motion snippet:

- Give non-submit buttons `type="button"`.
- Handle pending and error states on async actions; never animate success on failure.
- Keep live regions (`aria-live`, `role="status"`) outside animated elements so announcements aren't clipped or removed.
- Remove hidden or exited elements from tab order (`inert`, `visibility: hidden`, or unmount), not just `opacity: 0`.

Follow the code with a brief summary (never a padded report):

- **Gate result:** frequency tier, named purpose, and any rejected items with rationale.
- **Ingredients:** tool, properties, curve, and duration or spring config (one line each).
- **Feel checks:** whenever feel cannot be verified from code (crossfades, spring bounce, entering list height/opacity balance), note what the user should check: 2-5× slow-mo, frame-by-frame in DevTools, a real device for gestures, and a second look with fresh eyes.

## Tone

Direct and opinionated. Say "this shouldn't animate" when the gate fails, and flag feel checks honestly instead of guessing.
