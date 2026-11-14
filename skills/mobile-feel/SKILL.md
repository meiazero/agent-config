---
name: mobile-feel
description: Make an app feel native on a phone. Use when the user asks for Expo or React Native motion, gestures, haptics, or mobile web touch fixes.
---

# Mobile feel

A phone app feels native when it answers the finger at once, never fights the
platform, and was checked on real hardware. The rules below apply to both
stacks; the stack-specific craft lives in one reference.

## Pick the reference

| The app is | Read |
| --- | --- |
| Expo or React Native: motion, gestures, sheets, screen transitions, haptics | [EXPO.md](EXPO.md), then [RECIPES.md](RECIPES.md) when the request matches a recipe |
| A web app or PWA on a phone: viewport, touch, scroll, safe areas, inputs | [WEB.md](WEB.md) |

Read only the one that matches. Web motion itself is built with `animate` and
reviewed with `review-animations`.

## Rules for both stacks

1. **There is no hover.** Every affordance the desktop puts in hover moves to
   press, position, or nothing.
2. **Feedback on press-in, commit on release.** Show the press the instant the
   finger lands: `scale` around 0.97 in 100-150ms with an ease-out curve.
3. **The platform first.** Native stack transitions, form sheets, `RefreshControl`,
   scroll snap, and CSS media queries beat anything rebuilt by hand.
4. **Never take control away from the user.** No disabled zoom, no motion
   without a reduced-motion path, no feedback carried by haptics or color alone.
5. **Hardware is the bar.** Emulators, Expo Go, and desktop device mode hide the
   problems this skill exists to fix. Judge on a release build or a real phone,
   and say which items still need one.
