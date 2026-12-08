# agent-config

Versioned global instructions and skills installed across every coding agent on this machine: Claude Code, Codex, opencode, and Gemini.

## Layout

| Path | Contents |
| --- | --- |
| `instructions.md` | Global instructions, edited by hand |
| `skills/` | User-owned skills |
| `scripts/install.sh` | Links both into each agent |
| `scripts/test-install.sh` | Runs `install.sh` against a throwaway `HOME` |

## Install

Requires [rtk](https://github.com/rtk-ai/rtk) on `PATH`. Its own instructions live outside this repo.

```sh
scripts/install.sh          # dry run: prints every move, write, and link
scripts/install.sh --apply  # moves originals to ~/.agent-config-backup/<ts>/, then installs
```

| Repo | Claude | Codex | opencode | Gemini |
| --- | --- | --- | --- | --- |
| `instructions.md` | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | `~/.config/opencode/AGENTS.md` | `~/.gemini/GEMINI.md` |
| `skills/<name>` | `~/.claude/skills/` | `~/.codex/skills/` | `~/.config/opencode/skills/` | `~/.gemini/skills/` |

Every destination is a symlink, so edits to `instructions.md` or a skill take effect everywhere immediately. `skills/` is the single source of truth: any other skill in an agent's skills directory is moved to backup so every agent sees the same set.

Not managed here: agent settings and hooks, `~/.claude/skills-off/`,
`ai-memory-*` and `firecrawl*` skills (installed by their own tools), and memory.
