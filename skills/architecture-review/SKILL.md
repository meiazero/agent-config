---
name: architecture-review
description: Check code against its intended architecture and weigh proposed patterns or styles against their cost, reporting before changing anything. Use when the user asks for an architecture review, where new code should live, whether one module may depend on another, whether a design pattern is justified, or to choose between a monolith and services or a queue and pub/sub.
argument-hint: "[optional area, module, or proposal to judge]"
---

# Architecture Review

Find where the code violates its intended architecture and weigh proposed structure against its cost. Report only: change no code, list findings, and wait for approval. Approved structural fixes go to `untangle-codebase`; decisions worth recording go to `agilespec` when the repo uses it.

## 1. Define the intended architecture

Read `docs/specs/project/architecture.md` and accepted entries in `decisions.md`, then the README and other docs. If nothing is written, infer it from the folder structure and confirm with the user in at most 5 questions.

State it as testable rules:

- which modules or layers exist;
- which may depend on which;
- what each hides.

## 2. Build the real dependency graph

Use what the repo already has (`dependency-cruiser`, `import-linter`, `madge`, `pydeps`, `go list -deps`). Otherwise write an uncommitted throwaway script over imports.

Resolve imports through path aliases and module config. Where imports miss an edge, inspect runtime wiring: dependency injection, plugin registries, routes, and data ownership. Dependencies go beyond calls — importing, extending, catching or throwing another module's exception, and referencing its types in signatures all count.

Overlay a co-change graph from roughly the last 200 commits (`git log -200 --name-only`), skipping lockfiles and bulk commits touching more than 20 files. Files that change together without an import often share a hidden coupling. Treat each pair as a lead and verify it in code before reporting.

## 3. Check

- **Direction.** Flag layers that skip down or call upward, domain models importing UI/framework/controller code, and stable code importing volatile code.
- **Back doors.** Coupling through a stable public interface is fine; coupling through another module's tables, files, globals, environment, or shared mutable state is not.
- **Leaky interfaces.** Flag signatures exposing implementation types (ORM rows, driver exceptions, internal collections) and getters exposing internal state.
- **Fan-out.** A module importing many others likely holds too many responsibilities. Exclude stdlib, stable core types, entry points, and composition roots.
- **Fan-in.** A heavily imported module must stay stable; flag it if it imports volatile code.
- **Transitive paths.** Follow chains, not just direct edges: `domain -> helpers -> db` breaks the rule just as `domain -> db` does.
- **Conceptual integrity.** Flag one concern solved two ways (two HTTP clients, two error styles, env-read config in one place and injected config in another).
- **Mud.** Flag cycles, dense all-to-all graphs, and areas where fixes routinely cause regressions. More docs or reviews will not fix this; incremental modularization will.
- **Decisions.** Check each accepted ADR's `Constraint` against every file its `Affects` matches.

## 4. Judge proposals

Any proposed or existing pattern, layer, or architectural style needs two things:

- a second concrete case that exists today, not a hypothetical future one (an external system or I/O boundary replaced by a test double counts as the second case);
- its concrete cost in this codebase: extra classes, indirection, latency, and deploys.

Without both, recommend the direct solution.

Defaults, cheapest first:

- **Communication.** Start with an in-process call. Use a queue when each message has one consumer, or pub/sub when one event fans out to many subscribers. Both require a stable message format and a persistent broker.
- **Deployment.** Start with a modular monolith. Split into services only with a proven need for independent deploys or scaling, and only when the team accepts distributed failures, added latency, split databases, and losing atomic transactions.
- **Shared instances.** Pass them as parameters. Singletons fit only truly unique resources and make testing harder.

## 5. Report

One table, ranked by risk:

| # | Finding | Where | Rule broken | Risk | Fix |
| --- | --- | --- | --- | --- | --- |

- Cite the rule and `file:line`, or the dependency edge between modules. Label findings resting on inferred rules or unresolved edges as hypotheses.
- For any recurring violation a tool can catch, propose an automated check (`import-linter`, `dependency-cruiser`, or an architecture test). Rules guarded only by prose erode.
- Add checks only after user approval.
