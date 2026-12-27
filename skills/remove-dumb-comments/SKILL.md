---
name: remove-dumb-comments
description: Flag comments that restate the code, are no longer true, or excuse code that should be fixed, then act on the approved ones. Use when the user asks to clean up comments or remove obvious ones.
---

# Remove Dumb Comments

A comment earns its place only when it says something the code cannot. Report first and change nothing until the user chooses.

## Invocation

| Command | Behavior |
|---|---|
| `/remove-dumb-comments` | Find the 10 lowest-value comments. |
| `/remove-dumb-comments <number>` | Find that many lowest-value comments. |
| `/remove-dumb-comments all` | Find every low-value comment. |

## Flags

| Flag | When | After approval |
|---|---|---|
| **Remove** | Restates the code, narrates steps, decorates (banners), holds commented-out code, or claims something no longer true | Delete the comment |
| **Fix code** | Explains a surprise in this project's own code that a rename, an extraction, or a type would make obvious | Fix the code, then delete the comment |
| **Enforce** | Asks readers to obey a constraint ("do not remove", "keep in sync with X") that a type, lint rule, or test could hold | Add the check, confirm it fails on a violation, then delete the comment |
| **Keep** | Carries a *why* from the list below that is still true | Nothing |

Never delete a `Fix code` or `Enforce` comment before its replacement exists: until then it is the only warning the reader has.

## Keep

- behavior forced from outside: a dependency, platform, vendor, protocol, browser, or version;
- infrastructure, deployment, or architecture reasons;
- intent, trade-offs, and constraints the code cannot express;
- links to specifications, RFCs, ADRs, bugs, issues, or tickets, and TODOs with context;
- license headers and documentation of a public API.

## Check before you keep

Words such as "workaround", "IMPORTANT", "do not remove", and "temporary" do not prove a comment is right. Trace the symbol, version, or ticket it names. If the reason is gone, flag it `Remove` and cite what changed. If you cannot tell, use `Keep` and say what you could not confirm.

Treat a lint or type suppression (`eslint-disable`, `@ts-ignore`, `# type: ignore`, `noqa`) as a comment too. Look up the rule: when it protects correctness or safety, flag the code it hides as `Fix code`. When it is only style, keep it.

## Workflow

1. Resolve the limit from the invocation (default 10). It counts `Remove` rows; add at most 5 `Fix code` and `Enforce` rows, or every one with `all`.
2. Search source files; skip generated output, vendored dependencies, lockfiles, and documentation.
3. Rank candidates from most redundant to least.
4. Get each candidate's age with `git blame -L <line>,<line> --date=relative -- <file>`; mark uncommitted lines `uncommitted`.
5. Present the table below, then ask for approval (see Feedback).
6. A yes to the removals approves only the `Remove` rows. `Fix code` and `Enforce` rows change code or add checks, so they need their own yes. After a no, ask about each, naming it by its exact text, not its location.
7. Apply only the approved rows.
8. Run the project's lint and typecheck, plus the tests that cover any code you changed; fix anything the changes broke.

Search directly. Only when the candidates span more than 20 files and a subagent is available, delegate the search to one read-only subagent, requesting exact path, line, comment text, and 1–3 surrounding lines. Check every `Keep` and `Fix code` yourself.

## Required Output

Use exactly these columns:

```markdown
| Comment | Where | Age | Why |
|---------|-------|-----|-----|
| `// increment the counter` | `cart.ts:12` | 8 months ago | *Remove.* Restates `count++` verbatim. |
| `// workaround for Safari 14` | `video.ts:40` | 3 years ago | *Remove.* The browserslist starts at Safari 17. |
| `// d is the discount, not the date` | `price.ts:8` | 5 weeks ago | *Fix code.* Rename `d` to `discount`. |
| `// keep in sync with roles.sql` | `roles.ts:3` | 1 year ago | *Enforce.* A test can compare both lists. |
| `// debounce avoids hammering the API on each keypress` | `search.ts:21` | 1 year ago | *Keep.* Explains intent, not mechanics. |
```

- **Comment**: Include the exact comment text in backticks.
- **Age**: Use the relative `git blame` age.
- **Why**: Start with the flag, then give one short reason or the exact change.

List a `Keep` row only when the comment looked removable and turned out not to be.

## Feedback

After presenting the table, ask one plain question: whether to remove all the recommended comments.

When the table has `Fix code` or `Enforce` rows, ask in the same message whether to apply those too, and say what they change.
