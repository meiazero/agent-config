# agent-config

Versioned global instructions and skills installed across every coding agent on this machine: Claude Code, Codex, opencode, and Gemini.

## Layout

| Path | Contents |
| --- | --- |
| `instructions.md` | Global instructions, edited by hand |
| `skills/` | User-owned skills |
| `scripts/install.sh` | Links both into each agent |
| `scripts/test-install.sh` | Runs `install.sh` against a throwaway `HOME` |
| `scripts/check.sh` | Runs local tests and validators; requires Python, Node.js, and uv |
| `scripts/check-docs.py` | Checks local Markdown links, heading anchors, and skill metadata in a directory |

Run `uv run scripts/check-docs.py .` from the repo root; replace `.` with another directory to check a different documentation tree. uv installs the script's declared parser dependencies in an isolated environment. No instruction text, file-size limits, or repository layout is required.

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

Every destination is a symlink, so edits to `instructions.md` or a skill update on disk everywhere immediately (clients that cache instructions at startup may need a reload). `skills/` is the single source of truth for user-owned skills: any unmanaged skill in an agent's skills directory is moved to backup so every agent sees the same set, though individual clients may still load built-in or external skills.

Not managed here: agent settings and hooks, `~/.claude/skills-off/`,
`ai-memory-*`, `firecrawl*`, and `synced` skills (installed by their own tools), and memory.
