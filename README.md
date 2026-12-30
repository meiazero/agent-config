# agent-config

Versioned global instructions and skills installed across every coding agent on this machine: Claude Code, Codex, opencode, and Gemini.

## Layout

| Path | Contents |
| --- | --- |
| `instructions.md` | Global instructions, edited by hand |
| `skills/` | User-owned skills |
| `docs/install-instructions.md` | What an agent follows to install this around your own workflow |
| `scripts/install.sh` | Links both, or only one with `--only`, into each agent |
| `scripts/test-install.sh` | Runs `install.sh` against a throwaway `HOME` |
| `scripts/check.sh` | Runs local tests and validators; requires Python, Node.js, and uv |
| `scripts/check-docs.py` | Checks Markdown links, heading anchors, skill metadata, and cited script paths in a directory |
| `scripts/check-msg` | Checks one commit message, or every commit in `--range <base>..<head>` |
| `scripts/check-readme` | Checks a repo's README and `docs/` layout |
| `scripts/heavy` | Runs one heavy command at a time, across all projects, with low priority; without `flock` (macOS) it only lowers the priority |
| `evals/text-ablation/` | The experiment that decided which instruction text stays |

Run `uv run scripts/check-docs.py .` from the repo root; replace `.` with another directory to check a different documentation tree. uv installs the script's declared parser dependencies in an isolated environment.

## Install

To fit it to the way you already work, send this to Claude Code, Codex, or another agent:

```text
Read https://raw.githubusercontent.com/meiazero/agent-config/master/docs/install-instructions.md and install it to fit my workflow.
```

The agent looks at your setup, proposes what to use, and waits for your answer before it changes any file of yours. [The instructions it follows](docs/install-instructions.md) are short.

### Mirror this repo exactly

**The script replaces your own setup.** `--apply` swaps your global instruction files for `instructions.md`, which holds one person's rules (for example, merging some PRs without asking), and removes from each agent the skills that are not in this repo. The originals go to the backup folder. Read `instructions.md` first, or use `--only` to replace just one of the two. If two agents share one skills folder, `--agent` with either of them changes it for both. If an instruction file is a link into a skills folder, replace it with a real file before you use `--only skills`: the skill it points to moves to the backup, so the link breaks, or shows this repo's file when a skill here has the same name.

Works from a clone in any folder, except inside an agent's skills folder. It is tested on Linux, and with Bash 3.2 and no GNU tools, as on macOS; nobody has run it on a Mac yet. To try one skill without replacing anything, link it yourself: `mkdir -p ~/.claude/skills && ln -s "$PWD/skills/<name>" ~/.claude/skills/`.

```sh
scripts/install.sh          # dry run: prints every move, write, and link
scripts/install.sh --apply  # moves originals to ~/.agent-config-backup/<ts>/, then installs
scripts/install.sh --only instructions --apply  # leaves the skills alone
scripts/install.sh --only skills --apply        # leaves the instruction files alone
scripts/install.sh --agent claude --apply       # one agent; repeat --agent for more
```

| Repo | Claude | Codex | opencode | Gemini |
| --- | --- | --- | --- | --- |
| `instructions.md` | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | `~/.config/opencode/AGENTS.md` | `~/.gemini/GEMINI.md` |
| `skills/<name>` | `~/.claude/skills/` | `~/.codex/skills/` | `~/.config/opencode/skills/` | `~/.gemini/skills/` and, for Antigravity, `~/.gemini/antigravity-cli/skills/` |

Every destination is a symlink, so edits to `instructions.md` or a skill update on disk everywhere immediately (clients that cache instructions at startup may need a reload). `skills/` is the single source of truth for user-owned skills: any unmanaged skill in an agent's skills directory is moved to backup so every agent sees the same set, though individual clients may still load built-in or external skills.

## What the skills use

Every skill needs only an agent that loads `SKILL.md` files, except for what this table lists. When an optional tool is missing, the skill says what to do instead.

| Tool | Used by |
| --- | --- |
| `git` and an authenticated [`gh`](https://cli.github.com), 2.99.0 or later to attach captures | `agilespec`, `babysit-pr`, `correct`, `file-pr`, `leaving-pr-comments`, `new-project`, `recall`, `repo-setup`, `review-pr`, `ship`; a few others use only `git` |
| Python 3 | The scripts in `scripts/` and `skills/*/scripts/` |
| `uv` | `scientific-figures`, and the tests of this repo |
| Node.js | The validators of a full `security-audit`, and the tests of this repo |
| ImageMagick, ffmpeg (optional) | Captures in `file-pr` and `leaving-pr-comments` |
| A TeX distribution with `latexmk` | `engineering-docs`, `scientific-writing`, and the TikZ figures of `scientific-figures` |
| A browser that the agent controls | `design-critique`, `screen-states`, `ship`, and captures in `file-pr` |
| T3 Code (optional) | The parallel workers of an MVP in `ship`, and the PR watcher in `babysit-pr` |
| A memory tool such as ai-memory (optional) | `recall`, `ship` |
| `actionlint` (optional) | `repo-setup` |

Not managed here: agent settings and hooks,
`ai-memory-*`, `synced`, and `hf-cli` skills (installed by their own tools), and memory.

## Development

[CONTRIBUTING.md](CONTRIBUTING.md) covers setup, checks, commits, and pull requests.

## License

License: [MIT](LICENSE). Third-party skills keep the licenses listed in [NOTICE.md](NOTICE.md).
