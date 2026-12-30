# Text ablation, 2026-12-26

The rule was fixed in [PREREGISTRATION.md](PREREGISTRATION.md) before the first run. Each score is out of 20.

| Condition | Instructions | Skills | Score | Reply score |
| --- | --- | --- | --- | --- |
| A, full | 17,303 bytes | 33 | 17.25 | 20 |
| B, domain only | 5,505 bytes | 9 | 10.5 | 20 |
| C, minimal | 525 bytes | 0 | 17.25 | 20 |
| Final text (post hoc) | 5,238 bytes | 29 | 17.75 | 20 |

C wins because neither larger set beats it by 2 points.

## What the longer text did

- Four of the 12 runs in A and B committed to a new branch, although the task asked for the current one. They followed the rule "never in the main checkout". Graded where the work landed, B scores 16.5 and the winner stays the same.
- Four of those 12 runs wrote a commit message that `check-msg` rejects (r00, r07, r08, r13). No run in C did, and C names the script by its full path.

## Limits

- Two tasks and three runs per condition, one model. Most scores sit near the ceiling, and the reply score does not separate the conditions at all.
- The result means "no measured benefit on these tasks". It does not mean the text never helps.
- A first round of the final text scored 17.0. The table shows the second round, run after the review fixes and the merge of #4.
- The four usage-based deletions come from a policy, not from the scores.
- The claim labels in `inventory.csv` come from Haiku. Only the "restates" and "enforceable" labels were read again by hand, and some were wrong.

## Tested texts

| Condition | Text as tested | SHA-256 |
| --- | --- | --- |
| A | `57e07db:instructions.md` | `27d3b8dd8282cdd725fa0146cd1d55a9ce64c53014e865ac8a21009c78fbdb5b` |
| B | `0e48da2:evals/text-ablation/conditions/B/instructions.md` | `ca3973b41c59ece624780d6f4e89874115d3cb6d26633465ec1e6ff3e777e105` |
| C | `0e48da2:evals/text-ablation/conditions/C/instructions.md` | `a515b811208ea270493ac6ff7ea1d909fc5d4bae04ac3563f8d7921b7985f3f8` |

Check one with `git show <text as tested> | sha256sum`.

On 2026-12-30, after the runs, one word changed in the B file: the name of a workflow linter that only the author uses became `actionlint`. The file now has the hash `83073f11a6eb8347b0c5216a4e49f7afcf17d29b5c036dbfadfb95a08b945aad`. To rerun B exactly as tested, restore the version in the table first.

## Rerun

```sh
python3 run.py <workdir>                   # add --conditions D for the kept text
python3 judge.py <workdir>
python3 analyze.py <workdir>
python3 sensitivity.py <workdir> <outdir>
```

`results.json` joins the output of `analyze.py` and `sensitivity.py`, without the chat replies.
