---
name: research-depth
description: Take one research question to a defensible answer by trying to kill it cheaply, then running one experiment at a time. Use when choosing or comparing research ideas, checking whether an idea is new, planning a study, designing or running experiments, reading a result to decide what comes next, or deciding whether to continue, pivot, or drop a study. Not for literature surveys or for writing the paper.
---

# Research depth

One study answers one question. Spend effort on the next result that could change the answer, not on a wider plan.

Other skills own the rest: `new-project` creates the repo, `scientific-figures` draws the figures, `scientific-writing` writes and audits the text. The study repo's `AGENTS.md` and frozen protocol override this file.

## Find the stage

Read the study's plan file (`PLAN.md`, or the one its README names), its latest results, and past decisions in project memory. Then start at the first row that matches:

| Situation | Go to |
| --- | --- |
| Question answered, refuted, or out of budget | 5. Close |
| No question chosen, or several competing | 1. Pick |
| One idea or question, but no complete card, or a failed kill test | 2. Card |
| A card, but no kill test result | 3. Kill test |
| Kill test passed | 4. Loop |

Keep the card, log, and parked ideas in that one plan file, in the project's language. Edit it in place; git keeps the old versions, so never create `PLAN-v2.md`.

## 1. Pick

Offer at most three candidates. For each, give the question, the closest published work, the kill test, and the cost against the real budget: weeks to the deadline, GPU hours, and data already on disk. Recommend one and let the user choose.

Record each rejected idea with its reason. Bring it back only with a new result or source.

## 2. Card

Fill this in before writing pipeline code. It fits on one page.

```markdown
## Card
- Question: <one sentence that a measurement can answer>
- Edge: <strongest published result, with link> leaves open <what>
- Contribution: <new method | new measurement or empirical evidence | comparison or replication>
- Prediction: <direction, and the smallest effect that would matter>
- Refuted if: <the observation that would prove it wrong>
- Rival explanation: <simplest other cause> -> control: <the arm that isolates it>
- Unit and primary metric: <independent unit, n, one metric>
- Kill test: <check, threshold, cost>
- Budget: <deadline, compute, date to stop>
```

An empty field means the card is not finished. Take the smallest effect that matters from published seed variance or from the gap between known baselines; if neither exists, write "unknown" and measure seed variance in step 4 of the kill test. That is the only field allowed to wait. When comparing trained models, the unit is the training run, not the image or pixel.

Claim the least the study needs. When the method is not new but the question is open, frame it as an empirical study; a null result then still answers the question.

**Attack the novelty before planning around it:**

1. Split the idea into atomic claims, one mechanism each.
2. Give each claim to its own read-only subagent, without your opinion, and ask for the closest prior work. Without subagents, search each claim yourself.
3. Run at least two queries per claim: one in the domain, and one that states the mechanism with every domain word removed. For "fire detection datasets that record when each satellite input became available", the second is "features restricted to what was known at prediction time", which leads to feature stores and weather forecasting. "Nobody did this in <small subfield>" proves little if another field does it routinely.
4. Open the closest works yourself. Log the query, date, link, what each one does, and what it leaves open. An abstract or snippet cannot settle a claim, and an empty search does not prove absence.
5. If a claim falls, reframe around what survives or drop the idea. Never rebuild the same claim in other words.

## 3. Kill test

Run the cheapest check that could end the study before building the full pipeline. Write the threshold before looking at the result. Go in order of cost and stop at the first failure:

1. **On paper.** Put the extreme and typical input values into each term of the proposed quantity. Does any term vanish, become constant, or duplicate another? Does the whole merely track an obvious covariate? Can the planned test reject at this `n`? An exact two-sided signed-rank test on 5 pairs never goes below p = 0.0625, whatever the effect.
2. **On data already on disk.** Do the labels, coverage, and prevalence support the question? Does the signal show up in a small CPU sample?
3. **Ceiling.** Does an oracle, or the best achievable case, beat the simplest baseline by an effect that matters? If not, no method can.
4. **One small run.** Does the pipeline reproduce a known baseline number, end to end?

A failure is a result: log it and return to the card. Once the card is complete, change it only because of a new result or source. If the plan grew and no evidence arrived, stop planning and run the kill test.

## 4. Loop

Run one experiment per turn, named after its hypothesis, never "part A" or "exp3".

1. **Before.** Log the question, the prediction, and the next step for each possible outcome. If every outcome leads to the same next step, skip the experiment.
2. **Design.** Change one factor against a matched control. Tune every arm with the same budget, on data the final test never sees.
3. **Run.** Run what finishes in minutes. For training, GPU, cluster, or paid jobs, write the config and job script, then hand the user the submit command, the expected duration, and what to bring back.
4. **Doubt.** Before believing a result, look for leakage, a wrong unit of analysis, seed noise, and the rival explanation on the card. Check it on the raw paired observations; ratios and binned averages can create or hide a trend. Treat a surprisingly good number as a bug until those checks pass.
5. **Decide.** Log the number, its output file, and one decision: deepen, fix, narrow, pivot, or stop.

Deepen means explaining, bounding, or trying to break the current result: its mechanism, dose-response, or point of failure. Add a dataset, model, or metric only to remove a threat you can name. A second dataset does not rescue a null result.

Never change a seed, filter, metric, or threshold to move a result. Label anything decided after seeing the data as exploratory. Use the final test set once.

```markdown
## Log
| Date | Hypothesis | Prediction | Result (output file) | Decision |

## Parked
- <tangent, one line; do not pursue it now>
```

## 5. Close

Stop when the question is answered, the refutation condition is met, the budget date arrives, or two experiments in a row leave the decision unchanged. Recommend one: write it up, narrow it, pivot, or drop it. A pivot needs a result or source that motivates it, plus a list of the data and code it reuses.

Report in this order:

1. The answer, its number, and the output file behind it.
2. Where it holds, and what was not tested.
3. Every experiment that was run, including null, failed, and contradictory ones, in one line each.
4. What is still blocked, and what would unblock it.

Cut directions that were never tested. Never cut a result because it weakens the story. Hand this record to `scientific-writing`.
