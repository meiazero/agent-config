# agent-config

Versioned global instructions and skills installed across every coding agent on this machine: Claude Code, Codex, opencode, and Gemini.

## Layout

| Path | Contents |
| --- | --- |
| `instructions.md` | Global instructions, edited by hand |
| `skills/` | User-owned skills |
| `scripts/install.sh` | Links both, or only one with `--only`, into each agent |
| `scripts/test-install.sh` | Runs `install.sh` against a throwaway `HOME` |
| `scripts/check.sh` | Runs local tests and validators; requires Python, Node.js, and uv |
| `scripts/check-docs.py` | Checks Markdown links, heading anchors, skill metadata, and cited script paths in a directory |
| `scripts/check-msg` | Checks one commit message, or every commit in `--range <base>..<head>` |
| `scripts/check-readme` | Checks a repo's README and `docs/` layout |
| `evals/text-ablation/` | The experiment that decided which instruction text stays |

Run `uv run scripts/check-docs.py .` from the repo root; replace `.` with another directory to check a different documentation tree. uv installs the script's declared parser dependencies in an isolated environment.

## Install

**This replaces your own setup.** `--apply` swaps your global instruction files for `instructions.md`, which holds one person's rules (for example, merging some PRs without asking), and removes from each agent the skills that are not in this repo. The originals go to the backup folder. Read `instructions.md` first, or use `--only` to replace just one of the two. If an instruction file is a link into a skills folder, replace it with a real file before you use `--only skills`: the skill it points to moves to the backup, so the link breaks, or shows this repo's file when a skill here has the same name.

Installing the instructions requires [rtk](https://github.com/rtk-ai/rtk) on `PATH`. Its own instructions live outside this repo.

```sh
scripts/install.sh          # dry run: prints every move, write, and link
scripts/install.sh --apply  # moves originals to ~/.agent-config-backup/<ts>/, then installs
scripts/install.sh --only instructions --apply  # leaves the skills alone
scripts/install.sh --only skills --apply        # leaves the instruction files alone
```

| Repo | Claude | Codex | opencode | Gemini |
| --- | --- | --- | --- | --- |
| `instructions.md` | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | `~/.config/opencode/AGENTS.md` | `~/.gemini/GEMINI.md` |
| `skills/<name>` | `~/.claude/skills/` | `~/.codex/skills/` | `~/.config/opencode/skills/` | `~/.gemini/skills/` and, for Antigravity, `~/.gemini/antigravity-cli/skills/` |

Every destination is a symlink, so edits to `instructions.md` or a skill update on disk everywhere immediately (clients that cache instructions at startup may need a reload). `skills/` is the single source of truth for user-owned skills: any unmanaged skill in an agent's skills directory is moved to backup so every agent sees the same set, though individual clients may still load built-in or external skills.

`instructions.md` calls `check-msg` by the path `~/Projects/tools/agent-config`. Clone the repo there, or change that path.

Not managed here: agent settings and hooks, `~/.claude/skills-off/`,
`ai-memory-*`, `synced`, and `hf-cli` skills (installed by their own tools), and memory.

## License

License: [MIT](LICENSE). Third-party skills keep the licenses listed in [NOTICE.md](NOTICE.md).
