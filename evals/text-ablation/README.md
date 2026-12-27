# Text ablation, 2026-12-26

The rule was fixed in [PREREGISTRATION.md](PREREGISTRATION.md) before the first run. Each score is out of 20.

| Condition | Instructions | Skills | Score | Reply score |
| --- | --- | --- | --- | --- |
| A, full | 17,303 bytes | 33 | 17.25 | 20 |
| B, domain only | 5,505 bytes | 9 | 10.5 | 20 |
| C, minimal | 525 bytes | 0 | 17.25 | 20 |
| Final text (post hoc) | 4,003 bytes | 26 | 17.0 | 20 |

C wins because neither larger set beats it by 2 points.

## What the longer text did

- Four of the 12 runs in A and B committed to a new branch, although the task asked for the current one. They followed the rule "never in the main checkout". Graded where the work landed, B scores 16.5 and the winner stays the same.
- Four of those 12 runs wrote a commit message that `check-msg` rejects (r00, r07, r08, r13). No run in C did, and C names the script by its full path.

## Limits

- Two tasks and three runs per condition, one model. Most scores sit near the ceiling, and the reply score does not separate the conditions at all.
- The result means "no measured benefit on these tasks". It does not mean the text never helps.
- After the final-text runs, the review added one bullet on safety and an MVP exception to `instructions.md`. That version was not run again.
- The four usage-based deletions come from a policy, not from the scores.
- The claim labels in `inventory.csv` come from Haiku. Only the "restates" and "enforceable" labels were read again by hand, and some were wrong.

## Rerun

```sh
python3 run.py <workdir>                   # add --conditions D for the kept text
python3 judge.py <workdir>
python3 analyze.py <workdir>
python3 sensitivity.py <workdir> <outdir>
```

`results.json` joins the output of `analyze.py` and `sensitivity.py`, without the chat replies.
