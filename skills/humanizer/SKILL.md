---
name: humanizer
description: Rewrite AI-sounding prose. Use before showing or editing a prose deliverable (paper, dissertation, proposal, spec, ADR, deck, .tex), asked or not, and when the user asks to humanize, de-slop, or naturalize text.
license: MIT
metadata:
  version: "2.13.0"
---

# Humanizer: remove AI writing patterns

Rewrite AI-sounding text so it reads like the writer, not a chatbot, without changing meaning or inventing details.

Patterns come from Wikipedia's ["Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (WikiProject AI Cleanup, synced with the 13 November 2026 revision). Its core insight: "LLMs use statistical algorithms to guess what should come next. The result tends toward the most statistically likely result that applies to the widest variety of cases." As of October 2026, the top tells are mismatched Markdown (§21), canned change summaries (§27), source-availability disclaimers (§23), vague connection (§7), and record-based notability (§2).

## Pick the path

- **You are writing the text** (a section, spec, PR body, or report you draft yourself): follow [Write it clean](#write-it-clean) while drafting, run `scripts/tells.py`, and fix what it reports. Open [PATTERNS.md](PATTERNS.md) only for a pattern you are unsure about. Preserving claims and inventing nothing still apply.
- **You are rewriting text that already exists** (the user's, a coauthor's, or an earlier draft): follow [Rewrite existing text](#rewrite-existing-text) and read both [PATTERNS.md](PATTERNS.md) and [FALSE-POSITIVES.md](FALSE-POSITIVES.md) first.

## Write it clean

These rules prevent most of the catalog, in any language:

1. **Give each sentence one idea.** Split a sentence the reader has to read twice, but vary the length: a run of equally short sentences also sounds generated.
2. **Name who acts.** "The parser rejects the file", not "the file is rejected", unless the actor is unknown or does not matter.
3. **Say what it does, with the mechanism or the number.** Cut a sentence that could sit unchanged in another project's document.
4. **Use the literal word.** No abstract metaphor (*surface, substrate, landscape, north star, flywheel, pilar, ecossistema*) and no code that "knows", "wants", or "speaks", where a concrete word exists. Keep established technical terms such as *test harness* and *attack surface*.
5. **Give one thing one name,** and repeat it.
6. **Use plain verbs:** *is*, *has*, *uses*. Not *serves as*, *boasts*, *leverages*, *atua como*, *conta com*.
7. **State the point directly.** No "not just X, but Y", no announcement of what comes next, no objection nobody raised.
8. **List as many items as there are.** Do not round to three.
9. **End on the last fact.** No closing summary or optimistic outlook.
10. **Hedge once, only where the evidence is uncertain.** Name the source of an attributed claim or cut the claim.
11. **Write whole sentences,** with articles and verbs. No arrows, clipped fragments, or dashes as punctuation.

## Rewrite existing text

1. **Spot AI patterns.** Run `scripts/tells.py <file>` (or pipe text via stdin) first to catch mechanical tells (§8, §15, §16, §18, §19, §20, §25, §26), then check the text against [PATTERNS.md](PATTERNS.md), and drop any match that [FALSE-POSITIVES.md](FALSE-POSITIVES.md) excuses. Add `--skip-frontmatter` only when the input has known YAML metadata; Markdown rules alone do not identify metadata. Surface tells signal deeper issues (generic, unsupported, or fabricated content), so fix the underlying problem, not just synonyms.
2. **Preserve every claim.** Trim dull padding, expand useful points, and restructure paragraphs freely without dropping factual content.
3. **Invent nothing.** Add no fact, name, number, date, quote, or citation unless provided by the source or user. If a sentence needs a missing detail, ask or simplify. Opinions and reactions are fine when the writer's voice calls for them; factual inventions are not (fiction excepted).
4. **Match the voice.** Keep the source's register (formal, casual, technical) and add personality only where it fits.

Output format depends on input mode; see [How to return the result](#how-to-return-the-result). Run the same [rewrite process](#rewrite-process) in every mode.

## Match the writer's voice

When the user supplies a writing sample:

1. Study its sentence rhythm, word choice, paragraph openings, punctuation, recurring phrases, and transitions.
2. Mirror those habits, keeping casual wording and deliberate quirks intact.
3. Without a sample, follow the defaults below.

A writing sample overrides default style rules. If it uses em dashes, keep them at a similar rate instead of banning them under §15.

## Add personality only when it fits

Removing AI tells is not enough; the text must also read as human.

Bring out personality in essays, blog posts, opinions, and personal prose when it fits the writer. Keep reference, technical, legal, and factual writing neutral; never inject opinions or first-person narration where they do not belong.

Where personality fits, retain the writer's opinions, uncertainty, mixed feelings, humor, asides, and varied rhythm without inventing facts.

## Pattern catalog

Read [PATTERNS.md](PATTERNS.md) for watchlists and before/after examples across all 40 patterns:

- **Content (§1–§7):** inflated importance/legacy, name-dropping, shallow `-ing` analysis, sales language, vague sources, formulaic challenges/outlook/recognition, vague connection/association.
- **Language & grammar (§8–§14):** overused AI words, avoiding *is*/*are*, "not X but Y" and clipped negative endings, forced groups of three, synonym cycling / repeated openings, false "from X to Y" ranges, passive voice / missing subjects.
- **Style (§15–§21):** em/en/double dashes as clause punctuation (forbidden in final output unless the writer's sample uses them; keep en dashes in number/date ranges), excessive bold, lists with bold mini-headings, title-case headings, decorative emojis, curly quotes, mismatched markup.
- **Chatbot (§22–§27):** leftover chatbot text / HTML drafting comments, knowledge-limit disclaimers and guesses, sycophantic/clerk tone, placeholder text, tracking/citation artifacts (`utm_source=chatgpt.com`, `oaicite`), canned change summaries.
- **Filler & hedging (§28–§40):** filler phrases, stacked qualifiers, generic positive endings, over-hyphenated predicate pairs, fake deeper truth, announcing the next point, heading repeated in first sentence, writing about the previous version, forced dramatic fragments, formulaic sayings, fake-candid openings, answering unraised objections, rejecting fake alternatives.

## How to return the result

**Pasted text (default).** Show the first draft, a brief list of remaining AI tells, and the final rewrite.

**File mode.** Run the full process, but write only the final text back to the file. Edit prose only; leave code blocks, YAML metadata, data, and link targets intact (except tracking parameters stripped under §26). Reply with a brief summary listing any placeholders (§25) and suspect citations (§26).

**Embedded mode.** When invoked inside another task (PR, commit, document), return only the final text. Add one short note if you found truncated text (§22), placeholders (§25), or suspect citations (§26).

## Rewrite process

1. Run `scripts/tells.py` on the input, then read the source and flag deeper AI patterns from [PATTERNS.md](PATTERNS.md).
2. Draft a rewrite and read it aloud for rhythm, specificity, plain verbs (*is*, *has*), and register.
3. Verify two checks, treating any invented detail or dropped claim as an error:
   - **"What still sounds AI-generated?"**
   - **"Did the rewrite add or drop any fact, name, number, date, quote, citation, ranking, or claim?"**
4. Produce the final text, expressing points naturally rather than patching individual flagged words. Rewrite awkward paragraphs around their core point and run `scripts/tells.py` again to enforce §15 on dashes and confirm zero stray artifacts.

Return output per [How to return the result](#how-to-return-the-result).
