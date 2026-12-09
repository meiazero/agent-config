---
name: design-critique
description: Render a design, check it against ranked rules, and report before changing anything. Use when the user asks to review, critique, refine, or polish a design or screen, says it "feels off", or before showing or handing off a screen you built.
---

# Design critique

## Overview

Critique what users **see**, not source code: render first. Run [rules.md](references/rules.md) as a checklist, rank findings by user impact, and **report before editing** unless asked to refine. When refining, fix only what the findings name, then re-render and verify.

## When to use

- "Review this", "what's wrong with this screen?", "refine", "polish", "it feels off".
- Right after building a screen, before showing it.
- Before handing a design to engineering.

## When NOT to use

- Specific targeted edits ("fix the typo", "make it blue"): apply them directly, noting in one line any issue you spot that breaks accessibility, layout, or the screen's main action, without changing it.
- Motion-only reviews: use `review-animations`.

## Before you start

0. Read `DESIGN.md` at the project root if present.
1. Read the project's design system. **Where it intentionally differs from a default rule, the project wins**. Note the difference once instead of flagging it.
2. Pick an adapter in `references/adapters/`: `figma.md` for Figma, `html.md` otherwise (HTML/CSS or app code). If working from a static image, state that extracted values are estimates.
3. Choose the mode:
   - **review:** user asks for feedback ("review", "critique", "what's wrong") → report only.
   - **refine:** user asks to improve it ("refine", "polish", "fix it", "make it better").
   - **self-check:** your own unseen work (or when invoked by another skill) → fix in-scope findings, re-render, and present with a brief change summary.

## Steps

1. **Render and inspect.** Capture screenshots at desktop and (if responsive) phone widths. Evaluate from the user's perspective:
   - What grabs attention first?
   - Is that the most important element?
   - What is the single next action?

   If you cannot render, state that at the top and flag every finding needing a render to confirm.
2. **Audit every rule group** in [rules.md](references/rules.md): hierarchy, space, stability, interaction feel, contrast and color, text, consistency, and motion. Check every visible state, not just the default.
3. **Rank findings by impact:**
   - blocks or misleads;
   - slows down;
   - looks careless.

   Give the issue, location, impact, and fix for each.
4. **Review mode:** deliver the ranked report and **stop without editing any file** until the user selects fixes.
   **Refine and self-check modes:**
   - apply only the named fixes (no new layouts, sections, files, or restructuring);
   - **re-render** using the exact same command and sizes as step 1;
   - re-check changed areas;
   - report applied fixes and any open items.
5. **Shared components.** Never silently edit a shared component (e.g., a button used on 20 screens). Name it, list affected screens and code locations, and wait for approval before changing its definition.

## Rules (summary; details in references/rules.md)

| Group | Core check |
|---|---|
| Hierarchy | One clear focal point; at most one primary action; cut when in doubt |
| Space | No dead/oversized gaps or cramped groups; repeated rows align in fixed-width slots |
| Stability | Zero size jumps during loading, label swaps, selection, or toggles |
| Interaction feel | Hover quieter than selected; focus ring on keyboard only; pointer cursor only on links (follow project web convention) |
| Contrast and color | Small text legible on tinted/gray grounds; one strong color accent |
| Text | No orphan last words; headlines capped in lines; plain action-oriented copy |
| Consistency | Identical elements look identical everywhere; banners only for app-wide issues |
| Motion | Purposeful only; closing faster than opening; honors reduced motion |

## Done when

- **Review:** rendered (or explicitly noted otherwise), all rule groups checked, ranked report delivered, zero edits made.
- **Refine / self-check:** named fixes applied, re-rendered, re-checked, and changes/open items reported.

## Common mistakes

| Thought | Reality |
|---|---|
| "I can read the HTML/CSS, that's enough" | People see pixels. Wrapped titles, overlaps and shifts only show when rendered. Render, or say you couldn't. |
| "I'll include a fixed version so they see the result" | In review mode that's choosing for the user. Report; fix what the user picks. |
| "The loading button looks broken" | Name the class of problem: it **changes width**. Layout shift is the finding, and the fix is a fixed width with the label hidden under a spinner. |
| "The headline is long" | Check *how* it breaks: a one-word last line is a finding on its own. Balance the lines. |
| "While refining, I'll also add a max width, a phone layout and split the CSS" | Refine fixes the findings. Anything else is a new proposal: list it, don't do it. |
| "I couldn't render after the fixes" (when the first render worked) | Run the same command again. The re-check is the point of refining. |
| "Hover equals selected, that's a bug" | Check the project's guide first. If it says so on purpose, it's the user's rule. Note it, don't flag it. |
