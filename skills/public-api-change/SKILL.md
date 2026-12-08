---
name: public-api-change
description: Change or document an interface that code outside the repo depends on, without surprising its consumers. Use when a change touches the signature or behavior of an exported function, class, package, CLI, or HTTP endpoint used by other teams or published, or when the user asks to document an API or write release notes.
argument-hint: "[symbol, endpoint, or package]"
---

# Public API Change

External consumers break silently. Apply this skill only to interfaces used outside the repo. For internal interfaces, update all callers in the same diff and skip deprecation — compatibility layers for code you own are pure drag.

## 1. Find consumers

- Inside the repo, `grep` for the symbol or route.
- Outside it, check OpenAPI specs, published packages, and agent instruction files, and ask the user who calls it.
- Treat any interface with unknown consumers as public.
- Follow any accepted entry in `docs/specs/project/decisions.md` that affects the interface.

## 2. Classify the change

| Kind | Example | What catches it |
| --- | --- | --- |
| Internal | Faster query, same results | No impact on consumers |
| Syntactic break | Renamed parameter, removed field, moved route | Consumer compiler or first call |
| Behavioral break | Same signature, different result, side effect, or error | Only a test — write one pinning the new behavior |

Compare the last released contract against the proposed one at the consumer boundary, not just the signature: defaults, response and error shapes, exit codes, side effects, and serialized data or events. Behavioral breaks are the most dangerous because they ship silently.

## 3. Break deliberately

Ask the user which path to take, with a recommendation:

- **Evolve compatibly (preferred).** Add an optional parameter with the previous default, an optional response field, or a new entry point without altering existing ones.
- **Deprecate.** Keep the old entry point delegating to the new one, marked deprecated in the language's idiomatic way with the replacement and removal version. For HTTP, send `Deprecation` and `Sunset` headers and set `deprecated: true` in OpenAPI. Never delegate a behavioral break — the old entry point must keep the old behavior.
- **Major bump.** Release a breaking version with a one-line migration note.

Confirm before implementing any known or possible break. When deprecating, prove the old entry point still matches the released contract via a test built from an existing consumer call or contract fixture.

Version packages with SemVer. Keep the repo's existing HTTP versioning scheme (path or header).

Breaking a cross-team contract usually warrants an ADR; propose one via `agilespec` when the repo uses it.

## 4. Don't leak internals

Use domain types in signatures and errors — never ORM rows, driver exceptions, or internal collections. Leaks turn internal refactors into breaking changes.

## 5. Document what callers can't see

Write brief reference docs for every public contract you add, change, or are asked to document. Skip what type signatures already state, and cover:

- purpose in one or two sentences;
- parameters, return value, and errors;
- preconditions and side effects;
- one concrete example.

Omit implementation details — they change without affecting callers and go stale fast.

For **endpoints**, also document:

- HTTP method, path, and auth;
- parameter table (type and required/optional);
- one sample request and response;
- status codes and rate limits.

Update OpenAPI, GraphQL, Protobuf, or CLI `--help` in the same diff.

## 6. Release notes

Add a changelog entry in the repo's format stating what changed, whether it breaks, and a one-line migration step.
