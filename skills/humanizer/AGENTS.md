# Guide for agents

How to edit Humanizer without breaking its package or prompt.

## What this repo contains

Humanizer is a Markdown agent skill with no build step; `SKILL.md` is the prompt agents load. Keep instructions portable rather than tied to one or two tools.

## Key files

- `SKILL.md`: main skill prompt (YAML metadata, path choice, drafting rules, rewrite workflow, voice rules, output modes).
- `FALSE-POSITIVES.md`: what not to flag and which human details to keep, read when rewriting existing text.
- `PATTERNS.md`: full reference catalog for all 40 numbered patterns and before/after examples.
- `scripts/tells.py`: deterministic pre-pass for mechanical AI tells (§8, §15, §16, §18, §19, §20, §25, §26).
- `README.md`: installation, usage, pattern tables, and changelog.
- `.claude-plugin/plugin.json`: Claude plugin manifest pointing at root `SKILL.md`.
- `.claude-plugin/marketplace.json`: Claude marketplace descriptor.
- `scripts/validate-package.py`: validates package integrity and synced metadata.

## Rules for changes

Keep `SKILL.md` and `README.md` in sync:

- **Patterns:** if you add, remove, or renumber any of the 40 patterns, update the README tables, headings, validator, and cross-references.
- **Version:** match `metadata.version` in `SKILL.md`, the top README changelog entry, and `.claude-plugin/plugin.json`. Never add a top-level `version` field to `SKILL.md`.
- **Compatibility:** keep install and usage guidance agent-neutral (Claude Code, OpenCode, and Codex are examples, not limits).
- **History:** add a brief README changelog line for behavior changes or non-obvious fixes.
- **Checks:** run `python3 scripts/validate-package.py`, `npx skills add . --list`, and `claude plugin validate .` before publishing.

## Writing style

Use Plain Language in code comments, prompts, documentation, descriptions, validation messages, and progress reports.

- Lead with the main point.
- Use common words and active voice.
- Keep sentences and paragraphs short.
- Use one term for the same item.
- Use `must` for requirements.
- Use headings, lists, and tables when they help the reader.
- Remove repeated or unnecessary words.
- Limit acronyms and explain technical terms.
- Avoid double negatives.
- Keep exact identifiers, commands, paths, schema fields, quotations, watched phrases, and behavior-bearing examples.
- Keep the full technical meaning.

## Editing the skill

- Keep the YAML metadata valid.
- Treat the prompt below the metadata as the product.
- Prefer a short, clear instruction over another exception or repeated explanation.
