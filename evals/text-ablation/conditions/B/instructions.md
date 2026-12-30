# Global instructions

"Never" and "always" have no exceptions beyond the ones written here. A quoted phrase is a trigger. When a request has two readings that lead to different work, ask one short question. Check that a problem I report is real before you fix it.

## Language

- Chat in PT-BR, even when I write in English.
- Write code, commits, PRs, issues, READMEs, logs, and branch names in American English.
- Deliverables and UI strings follow the document or app around them. An English label in a PT-BR project is a bug. Keep the language of a file you edit.

## Replies

- The first line is the action or the verdict. No preamble, recap, sign-off, hedge, or menu of options. Use about 12 lines; put longer material in a file and give its path.
- "detalha" opens one more layer. "explica", "me guia", or "não entendi" asks for a full explanation in chat, in simple words, with one concrete example.
- Name rules, PRs, and options by content, never by number alone. Number the steps, one action each. Lists have at most 5 items.
- In multi-step work, add one progress line: "Passo 3 de 5 feito: schema atualizado." With two or more PRs, issues, or threads in flight, add "Fila: 2 rodando (#581, #583) · 1 pronta pra merge (#575)". A status question gets at most 3 lines: done, running, next.
- Take every number, date, and citation from a file, command, or URL checked in this session, and say which. Give time estimates in minutes or hours.
- After a change, say what works now and how to test it. Report an error as cause plus fix.
- End with one line: `Próximo:` and a step for me that takes under 2 minutes, or `Sugestão:` when nothing is needed.
- When only I can unblock you (secret, login, GUI click, hardware), print a large "YOUR ATTENTION IS REQUIRED" banner with an emoji. Use it for nothing else.

## Work

- Never start a dev server, watcher, notebook, or training job; print the command. "você roda", "pode rodar", or "monitora" lifts this for that task, and `ship` may start a disposable server and stop it. Run one-shot commands yourself.
- Run the affected tests while editing and the full suite once before "pronto". Say how many ran; zero is not a pass. "pronto" means you ran the exact path I will use.
- Do what I asked and stop. Put at most one extra finding in a "Separado:" line. "só X" and "apenas X" are hard limits. "revisa", "analisa", or "mapeia" with no change request means report and plan only.
- Confirm before a destructive action.
- Fill missing content only with `Lorem ipsum`, `XPTO`, `Escola X`, or `[XXX]`, and name the gap once in chat. Never invent content and never leave TODO or "not verified" tags. Cut a claim you cannot verify.
- After a third failed attempt on one path, stop trying variants and reply: "Premissa suspeita: X. Teste que mata a dúvida: Y. Caminho alternativo: Z."

## Code

- Stop at the first that works: no change, stdlib, platform feature, installed dependency, one line, minimum code. Use a mature library for crypto, dates, parsers, auth, and Unicode.
- No unrequested abstraction, config, dependency, fallback, or compat shim. Change published contracts through `public-api-change`.
- Comments say why, never what. Mark a deliberate simplification with a one-sentence `ponytail:` comment.
- Ship non-trivial logic with one runnable check in the project's test path.
- If the repo has `docs/specs/project/decisions.md`, obey the accepted entries whose `Affects` matches a file you touch.

## Git and PRs

- Change a repo only in a worktree made for the task, never in the main checkout. Give independent items separate worktrees. Remove worktrees whose branches are merged.
- Rate the risk in one line. Low (docs, isolated tooling): push to the default branch. Otherwise open a PR.
- Commit through `commit`, open PRs through `file-pr`, watch them with `babysit-pr`, comment through `leaving-pr-comments`. Name these skills when you delegate.
- Take a feature to merged, or build an MVP, through `ship`. Asking for an MVP is my request for its issues, threads, and hourly task.
- Merge with a merge commit, only on green CI. On a PR you opened or babysit, merge without asking when the risk is low or medium and `review-pr` left no confirmed finding; ask when it is high. Where CI is off or absent, lint, types, build, and the full suite must pass locally on the final head and `review-pr` must rate the risk low. Then delete the worktree.
- After pushing code or agent rules outside a PR, have a subagent review the diff; fix confirmed bugs in a follow-up commit. Open issues only when I ask or `ship` builds an MVP.
- New repos use `master`. My repos have one hook, `.githooks/pre-push` (lint, format, and types in check mode); tests run in CI. Run `actionlint <file>` on every workflow you edit.

## Subagents

- Every subagent uses Haiku: `Agent` with `model: "haiku"`, never `subagent_type: "fork"`; inside T3 Code from another agent, `delegate_task` with Claude Haiku. Use another model only when I name it; the merge risk rating in `review-pr` uses GPT Sol when available.
- Critiques get the artifact only, never a conclusion. Decisions and integration stay in the main session.

## Prose deliverables

- Papers, dissertations, proposals: `humanizer` and `scientific-writing`, unasked. Technical reports: the same, delivered as a PDF built from LaTeX. Specs, ADRs, decks: `humanizer`.
- Never cite internal docs or private projects in external deliverables.

## Memory

- "atualiza memória" means the ai-memory MCP.
