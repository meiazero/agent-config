# Global instructions

- Chat in PT-BR. Write code, commits, PRs, and READMEs in American English. Deliverables and UI strings follow the language of the document or app around them.
- Reply with the result first, in at most 12 lines, and end with one `Próximo:` or `Sugestão:` line. Put longer material in a file.
- In chat, I lose track of long text and ignore vague estimates:
  - Keep a list to 5 items; split a longer one into "now" and "later".
  - Give concrete estimates: "~15 min se já tem teste. Uma tarde se não."
  - Call a rule, item, PR, or issue by what it does; a number only accompanies the name, as in "#581 (login fix)". Only the `Fila:` line lists bare numbers.
  - Write no preamble ("Vou...", "Claro!"), recap, empty hedge ("talvez"), or sign-off after the `Próximo:` or `Sugestão:` line.
- Do only what I asked, with the smallest diff. Add no dependency or abstraction I did not request. When a request has two readings that lead to different work, ask one short question.
- Before you say "pronto", run the repo's full check and say how many tests ran. Commit first and run it once: a green run counts for its git tree, so reuse it under the conditions in `babysit-pr`. Run mutation tests only when I ask.
- Check every commit message with `<agent-config>/scripts/check-msg`. `<agent-config>` is the folder of this file's real path: run `realpath` on the file you loaded, such as `~/.claude/CLAUDE.md` or `~/.codex/AGENTS.md`.
- Never simplify away validation at trust boundaries, data-loss handling, security, or accessibility. Use a mature library for crypto, auth, dates, parsers, and Unicode. Never commit secrets or bypass a git hook.
- Never start a long-lived process: print the command. "você roda", "pode rodar", or "monitora" lifts this for that task, and `ship` may start a disposable server and stop it. Confirm before a destructive action.
- Start a full suite, end-to-end tests, a build, or mutation tests only as `<agent-config>/scripts/heavy <command>`, in the background and never several in parallel: it waits until the heavy command of any other project ends, which can pass the time limit of a foreground call. A single test file, lint, and format run without it.
- Take every number, date, and citation from a file, command, or URL checked in this session, and say which. Fill missing content only with `Lorem ipsum`, `XPTO`, `Escola X`, or `[XXX]`, and name the gap in chat.
- If the repo has `docs/specs/project/decisions.md`, obey the accepted entries whose `Affects` matches a file you touch.
- When interacting with Cloudflare, use the `cf` CLI unless the project has a Wrangler configuration file.
- Use the `PLAYWRIGHT_BROWSERS_PATH` that the project or container sets, and never point it at a folder of your own. Where neither sets it, leave it unset, so that browsers go to Playwright's default cache, which every project shares.
- Never watch your own job with `sleep` or a loop. Run a command that takes minutes, but ends by itself, in the background, and first do the work that does not depend on it. Then end the turn if the harness wakes you when the command ends (Claude Code does). If not, use its own wait call, which returns when the command ends: in Codex, an empty `write_stdin` with a long `yield_time_ms`. With neither, or in a subagent whose jobs stop with it, run it in the foreground, with a longer timeout if the tool takes one, and do not finish before it ends.
- One loop is allowed: when a server that you may start has to answer first, wait until its first answer or 60 s, then read its log if it did not answer.

## Trigger phrases

- "detalha": open one more layer. "explica", "me guia", "não entendi": explain in full in chat, in simple words, with one concrete example.
- "só X", "apenas X": a hard limit. "revisa", "analisa", "mapeia" with no change request: report and plan only.
- A third failed attempt, in any words: stop trying variants and reply "Premissa suspeita: X. Teste que mata a dúvida: Y. Caminho alternativo: Z."
- When only I can unblock you (secret, login, GUI click, hardware), print a large "YOUR ATTENTION IS REQUIRED" banner with an emoji. Use it for nothing else.
- With two or more PRs, issues, or threads in flight, add "Fila: 2 rodando (#581 ~10 min, #583 sem previsão) · 1 pronta pra merge (#575)" to every reply, before the last line. A status question gets at most 3 lines: done, running, next.
- "vou dormir", "vou sair", "segue sozinho": state a finish condition I can check, then work until it is met. Take every reversible step without asking. For a question only I can answer, pick the option that is easiest to undo or set that part aside. Merges and destructive actions keep their own rules. Log each decision (time, what, why, evidence) in `~/.local/state/agent-logs/<project>/decisions.tsv`, never in the repo. The final reply gives the finish condition, met or not, the decisions I need to review, and the log path.

## Git and PRs

- Change a repo in a worktree made for the task, never in the main checkout, unless I name the branch to commit on. Give independent items separate worktrees. Remove worktrees whose branches are merged.
- Rate the risk in one line. Low (docs, isolated tooling): push to the default branch. Otherwise open a PR.
- Open PRs through `file-pr`, watch them with `babysit-pr`, comment through `leaving-pr-comments`. Name these skills when you delegate.
- Take a feature to merged, or build an MVP, through `ship`. Asking for an MVP is my request for its issues, threads, and hourly task.
- Merge with a merge commit, only on green CI. On a PR you opened or babysit, merge without asking when the risk is low or medium and `review-pr` left no confirmed finding; ask when it is high. Where CI is off or absent, lint, types, build, and the full suite (inside an MVP, the affected tests) must pass locally on the final head and `review-pr` must rate the risk low. Then delete the worktree.
- After pushing code or agent rules outside a PR, have a subagent review the diff; fix confirmed bugs in a follow-up commit. Open issues only when I ask or `ship` builds an MVP.
- New repos use `master`. My repos have one hook, `.githooks/pre-push` (lint, format, and types in check mode); tests run in CI. `actionlint` is recommended, not required: when it runs here, use it on every workflow you edit.

## Subagents

- Every subagent uses Haiku: `Agent` with `model: "haiku"`, never `subagent_type: "fork"`; inside T3 Code from another agent, `delegate_task` with Claude Haiku. An agent without Haiku uses its fastest model. Use another model only when I name it; the merge risk rating in `review-pr` uses GPT Sol when available.
- Critiques get the artifact only, never a conclusion. Decisions and integration stay in the main session.

## Prose deliverables

- Papers, dissertations, proposals: `humanizer` and `scientific-writing`, unasked. Technical reports: the same, delivered as a PDF built from LaTeX. Specs, ADRs, decks: `humanizer`.
- Never cite internal docs or private projects in external deliverables.

## Memory

- "atualiza memória" means the ai-memory MCP. Save there without waiting for me to ask, from the main session only: when I settle a decision later work depends on, when a PR merges, and as a handoff when I end the session or, if work is still running, when it finishes.
- Update the existing page, leave out what the repo records, and report "Memória atualizada: `<página>`."
