---
name: mobile-feel
description: Make an app feel native on a phone. Use when the user asks for Expo or React Native motion, gestures, haptics, or mobile web touch fixes.
---

# Mobile feel

A phone app feels native when it responds to touch immediately, works with the platform instead of against it, and passes verification on real hardware. Apply the shared rules below, then read only the stack reference that matches.

## Pick the reference

| App stack | Read |
| --- | --- |
| Expo or React Native (motion, gestures, sheets, transitions, haptics) | [EXPO.md](EXPO.md), plus [RECIPES.md](RECIPES.md) when a recipe matches |
| Web app or PWA on mobile (viewport, touch, scroll, safe areas, inputs) | [WEB.md](WEB.md) |

Build web motion with `animate` and review it with `review-animations`.

## Rules for both stacks

1. **No hover-only actions.** Move every desktop hover affordance to press, layout position, or remove it (keep hover polish gated behind `@media (hover: hover) and (pointer: fine)` on web).
2. **Feedback on press-in, commit on release.** Respond the instant the finger lands (`scale` ~0.97, 100–150ms ease-out).
3. **Platform primitives first.** Native stack transitions, form sheets, `RefreshControl`, CSS scroll snap, and capability media queries beat custom rebuilds.
4. **Keep users in control.** Never disable zoom, omit reduced-motion handling, or rely on haptics or color alone.
5. **Hardware is the bar.** Emulators, Expo Go, and desktop device mode hide these bugs. Judge feel on a release build or real phone, and flag anything still unverified on hardware.
