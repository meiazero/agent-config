# PR Workflow

The `/commit --pr` path: ensure a feature branch, commit and push (per SKILL.md), then open or update a PR ready for review.

## Workflow

### 1. Ensure a feature branch

```bash
git branch --show-current
```

**Never commit to `main`/`master` unless explicitly requested.** If on main, create a feature branch named after the commit type — `feat/`, `fix/`, `refactor/`, `test/`, `chore/`, `docs/`:

```bash
git checkout -b <type>/<short-name>
```

Then commit and push per SKILL.md before continuing.

### 2. Gather context

```bash
git log main..HEAD --oneline 2>/dev/null || git log master..HEAD --oneline
git diff main...HEAD --stat 2>/dev/null || git diff master...HEAD --stat
```

### 3. Identify the source issue

Check conversation context, branch name, or commit messages for issue references (GitHub `#N` or Linear `TEAM-N`). If found, link it in the PR body.

### 4. Check whether a PR already exists

```bash
gh pr view --json number,title,body 2>/dev/null
```

### 5. Write the PR description

Build the title and body per **PR title format** and **PR body** below.

### 6. Create or update

**New PR** (add `--draft` only for `draft`):

```bash
gh pr create --assignee @me --title "<title>" --body "<body>"
```

**Existing PR** (also run `gh pr ready` on a draft, or `gh pr ready --undo` on a ready PR when `draft` was asked):

```bash
gh pr edit --title "<title>" --body "<body>"
```

Report the PR URL to the user.

## PR title format

```
<type>: <short description>
```

Same rules as commits: lowercase, imperative, under 70 chars. If a Linear ID is available: `TEAM-123 - <type>: <short description>`

## PR body

Two sections only. No checklists, no file lists, no templates.

```markdown
<issue_url>

### Background

1-2 paragraphs explaining the problem and the high-level approach.
Write naturally, like explaining to a colleague.

### Key Decisions

1. **Decision title**: brief explanation of the choice.
2. **Another decision**: what was done, stated as a fact.
```

Link the issue URL on its own line (no "Closes" keyword). Omit it if there is no source issue. Omit Key Decisions if there are none worth mentioning (small fixes). End the body with the `— Written by <model>` line the global instructions require; it is the one exception to the AI-mention and dash rules below.

## PR style

- **Fluid prose** in Background. Natural writing, not robotic.
- **Key Decisions stated as facts.** Say what you did, one sentence each. No justifying what you avoided or why alternatives were worse.
- **No implementation details in decisions.** Don't explain how the code works, just the architectural choice.
- **No file lists or changelogs.** GitHub shows that in "Files changed".
- **No AI mentions.** Never reference agents, Claude, copilot, or AI assistance.
- **No em dashes, en dashes, or double dashes.** Use colons, commas, or periods.
- **No "Closes" keyword.** Just link the issue URL on its own line.
- **Human voice.** Write like a developer wrote it.
