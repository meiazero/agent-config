# agent-config

One set of global instructions and skills, versioned, installed into every
coding agent on this machine: Claude Code, Codex, opencode, and Gemini.

## Layout

| Path | Contents |
| --- | --- |
| `instructions.md` | Global instructions, edited by hand |
| `skills/` | User-owned skills |
| `scripts/install.sh` | Links both into each agent |
| `scripts/test-install.sh` | Runs `install.sh` against a throwaway `HOME` |

## Install

Requires [rtk](https://github.com/rtk-ai/rtk) on `PATH`. rtk is external, so
its own instructions stay out of this repo.

```sh
scripts/install.sh          # dry run: prints every move, write, and link
scripts/install.sh --apply  # moves originals to ~/.agent-config-backup/<ts>/, then installs
```

| Repo | Claude | Codex | opencode | Gemini |
| --- | --- | --- | --- | --- |
| `instructions.md` | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | `~/.config/opencode/AGENTS.md` | `~/.gemini/GEMINI.md` |
| `skills/<name>` | `~/.claude/skills/` | `~/.codex/skills/` | `~/.config/opencode/skills/` | `~/.gemini/skills/` |

Every destination is a symlink, so an edit to `instructions.md` or a skill is
live everywhere without re-running the script. `skills/` is the only source:
any other skill in an agent's skills dir is moved to the backup, so every agent
sees the same set.

Not managed here: agent settings and hooks, `~/.claude/skills-off/`,
`ai-memory-*` and `firecrawl*` skills (installed by their own tools), and memory.
