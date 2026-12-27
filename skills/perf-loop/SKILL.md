---
name: perf-loop
description: Make software measurably faster, lighter, or smaller by looping one change, one measurement, keep or revert. Use when the user asks to optimize or speed something up ("otimiza", "está lento", "100x mais rápido"), to cut memory, bundle, or image size, or before reporting any speedup or regression. Not for model accuracy or research metrics (`research-depth`).
---

# Performance loop

A speedup counts only when a repeatable command shows it. Never claim one from reading the code.

A quick ballpark the user asked for needs one run: check that the work happened and nothing failed, and say it is one run. Everything else follows the loop.

## 1. Frame

1. Reproduce the slowness the user feels, with realistic data size, history, and concurrency. If no case reproduces it, fix the case before optimizing.
2. Choose one metric the user waits on or pays for (p50 of the slow action, peak memory, image size) and its direction. If the user named none, choose it, say so, and go on. When the request covers several targets ("os testes" with a unit and an e2e suite), time each one once, or a sample of a slow one, and start with the largest share you can change.
3. Treat "100x" as a target, not a promise. Profile first and compute the ceiling: removing a step that takes 10% of the run makes the run at most about 11% faster. Report the ceiling when it is below the target, then go for the largest share.

## 2. Build the measurement, then freeze it

Write one command that prints the metric, the error count, and how much work was done.

- Run production settings: release build, production flags, indexes, pools, and caches as warm or cold as production sees them.
- For a web app, also measure on a throttled network, since a fast local connection hides transfer cost.
- Check `uptime` and `nproc` first. On a busy machine, interleave the two sides so both see the same noise, and say so.
- Run a heavy and a light case. If the command cannot tell them apart, it measures the wrong thing.
- Record the baseline (median and range) and a green run of the tests that must keep passing.

Take at least 5 runs per side. When one run takes more than about 30 seconds, look for a smaller sample that moves with the full command, and loop on that sample. Without one, take 2 runs per side while looping and 3 for the final comparison, and claim only a gain well above the range. Always say how many runs stand behind a number.

Do not change the command after the baseline. If it turns out to be wrong, fix it and measure the baseline again.

If the command needs a running server, check that it answers before anything else. If it does not, give the user the command to start it right away, since they may be about to leave, and measure what runs without it meanwhile.

## 3. Loop

Each hypothesis names a mechanism from the profile ("defer X, it blocks first paint"), not a technique ("add memoization"). Try them in this order, since the first ones save the most:

1. Do not do the work, when nothing uses its result.
2. Do it once and reuse it.
3. Do it less often, or on less data.
4. Do it later, or while the user is not waiting.
5. Do it concurrently.
6. Do it cheaper.

For each hypothesis:

1. Make one change. When the profile shows that two changes only pay off together, because each one uncovers the limit the other removes, test them as one hypothesis: measure each alone and both together, and keep or revert the pair.
2. Measure both sides, alternating A, B, A, B.
3. Run the tests.
4. Keep it only when the gain is larger than the run-to-run range and the tests pass. Otherwise revert all of it. Never keep a change because it "might help".
5. Commit each kept change or pair by itself, through `commit`.
6. Log the attempt, kept or reverted, in `~/.local/state/agent-logs/<project>/perf-log.tsv`, never in the repo: hypothesis, before, after, range, verdict. Read the log before the next attempt.

After three rejects in the same category of the list above, change category.

## 4. Doubt the number

Before reporting or acting on a result, answer each question with evidence from a run:

- **Why not double?** Name what limits it now: CPU, disk, network, a lock, or the load generator.
- **Did the work happen?** The request arrived, the rows were written, the result was used. A cache hit, a skipped branch, or a lazy iterator nobody reads also looks fast.
- **Did it fail?** Rejected requests are often fast. Check that outputs are correct, not only present.
- **Is it possible?** Compare it with disk and network bandwidth and with the share of the run the change touched.
- **Does it matter?** Give the gain on the whole path the user waits for, next to any micro result.

## 5. Stop

Stop when the target is met, or when the largest remaining share cannot pay for its cost. Never relax the target or the metric to finish, and never trade correct behavior for speed.

Report, in this order:

1. The verdict: faster, slower, no measurable difference, or inconclusive.
2. Baseline to final, with unit, run count, range, and what limits it now: "p50 41 ms to 33 ms, 7 runs per side, range 32 to 35 ms, limited by JSON parsing".
3. Each kept change in one line, and the number of reverted ones.
4. The next idea worth trying and its ceiling.

Call it inconclusive when one side ran untuned, when you cannot name the limit, or when you could not check for errors and skipped work.
