---
name: architecture-review
description: Check code against its intended architecture and weigh proposed patterns or styles against their cost, reporting before changing anything. Use when the user asks for an architecture review, where new code should live, whether one module may depend on another, whether a design pattern is justified, or to choose between a monolith and services or a queue and pub/sub.
argument-hint: "[optional area, module, or proposal to judge]"
---

# Architecture Review

Find where the code breaks the architecture it is meant to have, and judge proposed structure against what it costs. This is a report: change no code, list the findings, and wait for approval. Approved structural fixes go to the `untangle-codebase` skill. A decision worth recording goes to `agilespec` when the repo uses it.

## 1. Write down the intended architecture

Take it from `docs/specs/project/architecture.md` and the accepted entries in `decisions.md`, then from the README and docs. When nothing is written, infer it from the folder structure and confirm it with the user, asking at most 5 questions.

State it as rules that can be checked:

- the modules or layers that exist;
- which may depend on which;
- what each one hides.

## 2. Build the real dependency graph

Use whatever the repo already has (dependency-cruiser, import-linter, `madge`, `pydeps`, `go list -deps`). Otherwise write a throwaway script over the import statements, and don't commit it.

Resolve imports through the project's path aliases and module config. Where imports can't show an edge, read the runtime wiring: dependency injection, plugin registries, routes, and which module owns which data. A dependency is more than a call. Importing, extending, catching or throwing another module's exception, and using its types in a signature all count.

Add the co-change graph from the last 200 or so commits (`git log -200 --name-only`), skipping lockfiles and bulk commits that touch more than 20 files: files that often change in the same commit with no import between them may be linked in a way the code doesn't show. Treat each pair as a lead, and confirm the link in the code before reporting it.

## 3. Check

- **Direction.** Flag a layer that skips the one below it or calls upward, a domain model that imports UI, framework, or controller code, and stable code that imports something more volatile than itself.
- **Back doors.** Coupling through a stable public interface is fine. Coupling through another module's tables, files, globals, environment, or shared mutable state is not.
- **Leaky interfaces.** Flag signatures that expose implementation types, such as ORM rows, driver exceptions, or internal collections, and getters that only hand out internal state.
- **Fan-out.** A module that imports many others likely has too many responsibilities. Imports of stdlib and stable types don't count, and neither do entry points and composition roots, whose job is wiring.
- **Fan-in.** A module many others import must be stable: flag it when it imports volatile code.
- **Transitive paths.** Follow chains, not just direct edges: `domain -> helpers -> db` breaks the rule as much as `domain -> db`.
- **Conceptual integrity.** Flag one concern solved two ways: two HTTP clients, two error styles, config read from the environment in one place and injected in another.
- **Mud.** Flag cycles, a dense graph where any module talks to any other, and fixes that keep causing new bugs in the same area. More docs or more review won't cure this; modularizing in steps will.
- **Decisions.** Check each accepted ADR's `Constraint` against the files its `Affects` matches.

## 4. Judge proposals

When a pattern, a new layer, or an architectural style is proposed or already present, it needs two things:

- a second concrete case that exists today, not one that might exist later. A boundary around an external system or I/O that tests must replace counts, since the test double is the second case;
- its cost stated in this codebase: the extra classes, the indirection, the latency, the deploys.

Without both, recommend the direct solution.

Defaults, from the cheapest up:

- **Communication.** Use an in-process call. Use a queue when each message has exactly one consumer. Use pub/sub when one event reaches many subscribers. Both of the last two need a stable message format and a persistent broker.
- **Deployment.** Use a modular monolith. Use separate services only with a proven need for independent deploys or independent scaling, and only when the team accepts distributed failures, latency, data split across databases, and the loss of atomic transactions between them.
- **Shared instances.** Pass them as parameters. A singleton fits only a resource that is truly one of a kind, and it makes tests harder.

## 5. Report

One table, ranked by risk:

| # | Finding | Where | Rule broken | Risk | Fix |
| --- | --- | --- | --- | --- | --- |

- Each finding cites the rule and `file:line`, or the edge of the graph from one module to the other. A finding that rests on an inferred rule or an unresolved edge is labeled a hypothesis.
- Each rule that keeps getting broken and that a tool could enforce gets a proposed check: an import-linter contract, a dependency-cruiser rule, or an architecture test. A rule guarded only by prose erodes.
- Add a check only after the user approves it.
