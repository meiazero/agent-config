---
name: security-audit
description: Review security. Use when the user asks for a security review, audit, or pen test.
---

# Security Audit

Find vulnerabilities that break a real trust boundary, then deliver source evidence, safe local reproduction, calibrated severity, and the smallest effective fix. This is a defensive, source-first workflow: without a concrete affected principal, resource, or security outcome, a candidate is not a confirmed finding.

## Operating modes

Default to guidance mode: loading this skill never automatically triggers a full audit or creates files.

- **Guidance mode**: for security questions, focused reviews, methodology, triage, or single-finding investigations, apply only the sections matching the question, without running all six phases or writing audit artifacts. Focused subagents may still return results inline.
- **Full audit mode**: use it when the user explicitly requests a codebase audit, pen test, end-to-end security review, or report artifacts. Read [FULL-AUDIT.md](FULL-AUDIT.md) for setup, write isolation, prior runs, profiles, and budget gates, then run all six phases.

When ambiguous, ask one short question before creating files or launching the full workflow.

## Platform terminology

This skill is agent-neutral:

- **Parent**: coordinating agent owning shared state.
- **Task tool**: platform subagent delegation mechanism.
- **`research` agent**: delegated agent for focused source exploration and verification.
- **`general` agent**: delegated agent for broad investigation and bounded local execution.
- **`subagent_type:`**: indicates which of the two roles owns a block.

Map to equivalent platform tools while preserving role, write-isolation, prompt, and independence boundaries.

## Universal execution safety

Applies in both modes. Source inspection is read-only. Run target-controlled builds, tests, processes, browsers, emulators, fuzzers, or fixtures only inside an OS-enforced sandbox providing all four controls:

- no external network (isolated loopback namespace only if local client/server traffic is required);
- empty environment populated strictly from an explicit safe allowlist, with scratch-local `HOME`, temp dirs, and caches;
- read-only target and toolchain, with target-controlled writes confined to the agent's assigned `scratch/` directory;
- explicit low CPU, memory, process, file-size, disk, and wall-clock limits.

Outside target-controlled processes, an agent may place a disposable source copy in its assigned `scratch/` when a build must write beside source. Never retain target-controlled files in guidance mode; in full audit mode, only trusted parent-side code promotes minimal non-secret outputs into `artifacts/` per [FULL-AUDIT.md#write-isolation](FULL-AUDIT.md#write-isolation). Never expose retained output dirs, peer agent dirs, host home, credentials, sockets, or shared services to target code. Never install or fetch dependencies. Use only local tools. If any sandbox control is unavailable, skip execution, record the exact missing control as a `needs_validation` blocker, and provide a safe validation plan.

Use dummy principals, fixtures, and secrets only. Never probe deployed endpoints, external services, shared infrastructure, production identities, other users' data, or live control planes; never stress live/shared availability, publish artifacts, mutate releases, spend paid API quota, or go past the minimum local effect needed to prove the defect. If the decisive fact lies outside source or sandboxed fixtures, mark it `needs_validation`.

## Core principles

### Require a boundary and result

Every candidate must name the lower-trust principal, accepted input/action, intended control, crossed boundary, affected principal or resource, and concrete observed or owner-observable result. Never elevate missing best practices, guessed deployment behavior, generic parser crashes, or self-impact into findings.

### Use bounded local evidence

Static analysis maps the source path; sandboxed local tests resolve behavior when all sandbox controls hold (minimal harness, unit test, small parser fixture, dummy-tenant test, rendered config, or isolated-loopback client). Stop at the minimum boundary effect (wrong return value, unauthorized dummy record, sanitizer hit, policy mismatch). Never build persistence, post-fault, or concealment material.

### Respect source visibility

Deployment controls, proxies, provider settings, browser headers, identity policies, broker ACLs, packaging, and topology are real controls. When required and absent from source, never guess either way. Emit `needs_validation` with the exact missing fact and a safe owner-observed or local check.

### Separate priority from certainty

Assign severity only to `confirmed` records, keeping likelihood and impact tied to demonstrated conditions and capping overall severity at demonstrated impact. `needs_validation` flags a blocked source-grounded hypothesis (not a low-confidence vulnerability) and carries no severity.

Severity anchors:

- **critical**: unauthenticated code execution, full data-store access, or arbitrary account takeover.
- **high**: complete defeat of an explicit security control with concrete consequences (auth bypass, cross-tenant read/write, stored XSS hitting other users, authenticated RCE, or unauthenticated remote denial of a shared service).
- **medium**: genuine boundary violation with limited blast radius, narrow resource scope, or uncommon preconditions.
- **low**: non-secret internal disclosure, or effects requiring sustained effort for minimal gain.
- **informational**: confirmed minimal-impact observation, mainly relevant as a prerequisite in a larger chain.

High vs. medium test: did the demonstrated result completely defeat an explicit control with real damage, or merely weaken it? If you cannot state concrete damage, severity is lower than it feels.

### Recommend the smallest effective source fix

For each confirmed finding, state the required invariant and the narrowest source change at the last trusted decision point, favoring repo-relative fixes and regression tests over generic advice. Describe fixes only; never modify target source.

## Full audit workflow

Read [FULL-AUDIT.md](FULL-AUDIT.md) first to resolve run paths, write isolation, prior runs, profile, and budget gates, then run all six phases in order:

1. **Reconnaissance**: map source, trust boundaries, local build paths, companion files, prior evidence, and initial deterministic coverage ledger ([RECONNAISSANCE.md](RECONNAISSANCE.md)).
2. **Coverage-led hunting waves**: assign isolated hunters from the ledger and collect structured results ([HUNTING.md](HUNTING.md), [ATTACK-CLASSES.md](ATTACK-CLASSES.md), and selected companions).
3. **Candidate validation**: deduplicate by fingerprint and hand every candidate to a fresh verifier ([VALIDATION-AND-REPORTING.md](VALIDATION-AND-REPORTING.md)).
4. **Structured output**: write all `confirmed`, `needs_validation`, and `rejected` records to `findings.json`. Validate `findings.json` against `report-schema.json` with `validate-findings.cjs`, and validate `coverage-ledger.json` with `validate-coverage-ledger.cjs`.
5. **Independent record verification**: verify final source claims with fresh agents and reconcile any corrections or verdict changes.
6. **Target-neutral report**: generate `REPORT.md`, `FINDINGS-DETAIL.md`, and `NEEDS-VALIDATION.md` strictly from final records, with zero live-probe instructions.

End only in one of two terminal states: (a) all Phase 6 artifacts written and both validators passing, or (b) `run_status: "incomplete"` recorded with its exact reason and disclosed in the report. Never stop mid-phase.

## Anti-patterns

1. Checklist deviations presented as vulnerabilities.
2. Defense-in-depth advice with no reachable boundary violation.
3. Live or shared-environment testing where bounded local evidence is insufficient.
4. Guessing provider, proxy, browser, identity, or deployment behavior not present in source.
5. Treating intended same-principal authority or self-impact as a cross-boundary result.
6. Reporting a parser or runtime effect stronger than the observed effect.
7. Emitting prose-only hunter results that cannot be deduplicated or verified.
8. Re-reporting carried same-source prior confirmed records or using them as exemplars that anchor the hunt.
9. Assigning severity to `needs_validation` records.
10. Writing the report before independent verification or letting prose and JSON disagree.
