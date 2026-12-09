---
name: leaving-pr-comments
description: Format and post GitHub PR comments on the user's behalf. Use before posting any PR comment, inline review comment, or reply.
---

# Leaving PR Comments

Prefix every agent-authored comment posted on the user's behalf with this GitHub note callout:

```md
> [!NOTE]
> 🤖 **<model> responding on behalf of <user>**

Actual comment starts here.
```

Use the verified public name of the authoring model (or the harness name if unavailable; never guess) and the user's name or GitHub login.

Before posting, inspect the comment, quotes, and attachments for secrets or private details.

Keep attribution inside the callout and the reply outside it. Start the attribution line with `🤖`. Never add horizontal rules, Setext underlines, headings, signature footers, or duplicate attributions.

Apply this format to top-level PR comments, inline review comments, replies to reviewers or bots, and resolution notes. Skip it on PR descriptions, commit messages, or text the user asked to post verbatim without attribution.

Write directly in English:

- Lead with the conclusion.
- Cite the code, behavior, check, or reproduction that supports the conclusion.
- Skip filler, canned thanks, and status narration.
- Separate verified facts from judgment.

To attach screenshots or recordings, convert images to WebP and videos to VP9 WebM (per `file-pr`), then run `gh pr comment <n> --body-file comment.md --attach './shot.webp#Alt text'`. `gh` uploads the file and rewrites matching `![alt](./shot.webp)` references. (`--attach` is unavailable on inline comments and `gh pr review`.)

Preview the Markdown before posting to check quoting and spacing, verify GitHub returns a comment or review URL, and resolve review threads only after the reply succeeds.
