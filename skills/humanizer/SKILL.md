---
name: humanizer
description: Rewrite AI-sounding prose. Use before showing or editing a prose deliverable (paper, dissertation, proposal, spec, ADR, deck, .tex), asked or not, and when the user asks to humanize, de-slop, or naturalize text.
license: MIT
metadata:
  version: "2.12.1"
---

# Humanizer: remove AI writing patterns

Rewrite AI-sounding text so it reads like the writer, not a chatbot, without changing meaning or inventing details.

Patterns come from Wikipedia's ["Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (WikiProject AI Cleanup, synced with the 13 November 2026 revision). Its core insight: "LLMs use statistical algorithms to guess what should come next. The result tends toward the most statistically likely result that applies to the widest variety of cases." As of October 2026, the top tells are mismatched Markdown (§21), canned change summaries (§27), source-availability disclaimers (§23), vague connection (§7), and record-based notability (§2).

## What to do

1. **Spot AI patterns.** Run `scripts/tells.py <file>` (or pipe text via stdin) first to catch mechanical tells (§8, §15, §16, §18, §19, §20, §25, §26), then check the text against [PATTERNS.md](PATTERNS.md). Add `--skip-frontmatter` only when the input has known YAML metadata; Markdown rules alone do not identify metadata. Surface tells signal deeper issues (generic, unsupported, or fabricated content), so fix the underlying problem, not just synonyms.
2. **Preserve every claim.** Trim dull padding, expand useful points, and restructure paragraphs freely without dropping factual content.
3. **Invent nothing.** Add no fact, name, number, date, quote, or citation unless provided by the source or user. If a sentence needs a missing detail, ask or simplify. Opinions and reactions are fine when the writer's voice calls for them; factual inventions are not (fiction excepted).
4. **Match the voice.** Keep the source's register (formal, casual, technical) and add personality only where the next section allows it.

Output format depends on input mode; see [How to return the result](#how-to-return-the-result). Run the same rewrite process in every mode.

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

## Check for false positives

### What not to flag

A person may use some of these patterns. When judging whether a text is AI-written, do not treat any item below as proof by itself. The rewrite rules, such as the dash rule in §15, still apply to your output:

- **Perfect grammar and consistent style.** Many writers are professionals or have been edited. Polish does not equal AI.
- **Mixed casual and formal styles.** This can reflect the writer's field, age, or personal habits.
- **"Bland" or "robotic" prose.** AI prose has *specific* tells. Generic dryness without those tells is just dry writing.
- **Formal or academic words.** §8 lists specific words that AI writing overuses. Do not simplify every formal word.
- **Letter-style opening or closing on a comment.** Salutations and sign-offs predate ChatGPT by centuries.
- **Common transition words in isolation.** *Additionally*, *moreover*, *consequently* are AI-coded only when piled up. One *however* is not a tell.
- **Curly quotes alone.** macOS, Word, Google Docs, and most CMSes auto-curl by default. Curly quotes only count when stacked with other tells.
- **Em dashes alone.** Many editors and journalists use them often. Em dashes are evidence only when paired with formulaic sales-y rhythm.
- **One short sentence for emphasis.** Flag dramatic fragments only when several appear in a row.
- **Deliberate repeated openings.** Writers may repeat an opening to build rhythm or pressure, as in "She came. She saw. She conquered." Change it only when the repetition adds nothing.
- **"Honestly" or "look" mid-sentence.** These are ordinary in casual writing. The tell is the standalone theatrical opener, not the word itself.
- **Useful limits and disclaimers.** Keep scope statements, legal and safety notices, real corrections, named objections, replies, and FAQ answers.
- **Real alternatives.** Keep options that a reader may consider in a design document, tutorial, or argument. Remove only an unlikely option that the text dismisses and never uses again.
- **Unsourced claims.** Most of the web is unsourced. Lack of citations doesn't prove anything.
- **AI detector scores.** Tools such as GPTZero have real error rates and miss paraphrased text. A score is not proof.
- **Human signs.** *Very*, *perhaps*, *tends to*, and definite claims such as "the only" or "was the first" are more common in human writing.
- **Varied word choice from non-native writers.** Some schools teach writers to avoid repeating words. Synonym cycling alone does not prove AI.
- **Copy and template accidents.** A bad paste can cut text off. Templates use example.com and brackets. Editors leave stray tags. Old access dates can come from copied citations.
- **Correct, complex formatting.** Visual editors and templates produce clean output without any AI.
- **Secondhand text.** Do not rewrite watched phrases inside quotations, titles, proper names, or examples where the phrase is being discussed rather than used.

When unsure, look for several patterns together. One em dash proves nothing. Several stock patterns in the same passage are stronger evidence.

### Human details to keep

These details often carry the writer's voice. Keep them unless they hurt the meaning:

- **Specific, unusual details.** Keep a real address, an odd quote, or a phrase such as "the lawyer who used to work upstairs from my dentist."
- **Mixed feelings and unresolved tension.** Keep lines such as "I think this is mostly good, but it bothers me, and I can't fully explain why."
- **Dated, era-bound references.** Slang, memes, or in-jokes that map to a specific year and subculture. Models lag by a year or more.
- **Deliberate first-person choices.** Keep a cut or word choice when the writer can explain why it belongs.
- **Variety in sentence length.** Real writing alternates short and long. AI writing tends toward an even, mid-length cadence.
- **Genuine asides, parentheticals, or self-corrections.** "(I keep wanting to say 'almost' here, but it really was certain.)" Models rarely interrupt themselves like this.
- **Edits made before November 30, 2022.** ChatGPT's public launch. Anything older than that is, with very rare exceptions, not AI-written.

---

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
