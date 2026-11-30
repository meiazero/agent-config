---
name: public-api-change
description: Change or document an interface that code outside the repo depends on, without surprising its consumers. Use when a change touches the signature or behavior of an exported function, class, package, CLI, or HTTP endpoint used by other teams or published, or when the user asks to document an API or write release notes.
argument-hint: "[symbol, endpoint, or package]"
---

# Public API Change

Consumers you can't see break silently. This skill applies only to interfaces used outside the repo. For internal ones, change every caller in the same diff and skip deprecation: compatibility layers for code you control are only weight.

## 1. Find the consumers

- Inside the repo, `grep` for the symbol or route.
- Outside it, look for an OpenAPI file, a published package, or the agent instruction files, and ask the user who calls it.
- An interface whose consumers are unknown counts as public.
- When `docs/specs/project/decisions.md` has an accepted entry that affects the interface, follow its constraint.

## 2. Classify the change

| Kind | Example | What catches it |
| --- | --- | --- |
| Internal | Faster query, same results | Nothing changes for consumers |
| Syntactic break | Renamed parameter, removed field, moved route | The consumer's compiler or its first call |
| Behavioral break | Same signature, but a different result, side effect, or error | Only a test, so write one that pins the new behavior |

Compare the last released contract with the proposed one at the consumer's boundary, not just the signature: defaults, result and error shapes, exit codes, side effects, and any serialized data or events consumers store or receive. A behavioral break is the dangerous one, because it ships with no error.

## 3. Break deliberately

Ask the user which path to take, with your recommendation:

- **Evolve compatibly (preferred).** Add an optional parameter with the old default, an optional response field, or a new entry point, without changing what exists.
- **Deprecate.** The old entry point stays and delegates to the new one. Mark it deprecated in the language's way, naming the replacement and the version that removes it. For HTTP, also send `Deprecation` and `Sunset` headers, and set `deprecated: true` in OpenAPI. Never delegate a behavioral break: the old entry point must keep the old behavior.
- **Major bump.** Release it as a breaking version, with one line on how to migrate.

Ask before implementing any confirmed break, or one you can't rule out. With deprecation, prove the old entry point still behaves as released with a test built from an existing consumer call or a contract fixture.

Version packages with SemVer. For HTTP APIs, keep the repo's existing versioning scheme, in the path or a header.

A break in a contract other teams rely on is usually worth an ADR. Propose one through `agilespec` when the repo uses it.

## 4. Don't leak the implementation

Signatures and errors use domain types, never ORM rows, driver exceptions, or internal structures. A leak turns every internal change into a break.

## 5. Document what callers can't see

**Each public contract you add or change**, or are asked to document, gets short reference docs. Leave out what the signature's types already say:

- its purpose, in one or two sentences;
- the parameters, the return value, and the errors;
- its preconditions and side effects;
- one example.

Leave the algorithm out: it changes without callers noticing, and a doc that describes it goes stale.

**Endpoints** also get:

- the method and path, and the auth;
- a table of parameters with their type and whether each is required;
- one request and one response;
- the status codes and the rate limits.

Update the OpenAPI, GraphQL, or Protobuf schema, or the CLI's `--help`, in the same diff.

## 6. Release notes

Add an entry in the repo's changelog format. Say what changed, whether it breaks, and how to migrate, in one line.
