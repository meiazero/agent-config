# Tables

Plots and method diagrams belong to `orx-figures`. This guide covers tables and keeping displays consistent with prose.

## When to use a table

- Prose for a handful of values.
- Table when exact numbers or multi-dimensional comparisons matter.
- Figure when patterns, distributions, or trends matter.
- Never repeat the same numbers across prose, table, and figure.

## Table rules

- Use `booktabs` (`\toprule`, `\midrule`, `\bottomrule`) with zero vertical rules.
- Never apply `\resizebox` or `\scalebox` (it distorts font size); trim columns, abbreviate headers with notes, or span `table*` instead.
- Place units and scales in headers or captions (`Time (s)`, `MAE ($\times 10^{-3}$)`), not every cell.
- Format intervals consistently (`estimate [low, high]`) and define them in the caption (e.g., 95% bootstrap CI over repositories).
- Keep decimal precision uniform within each column and justified by measurement accuracy.
- Distinguish zero, missing, unmeasured, and not applicable, defining each symbol in a note.
- Make every percentage recomputable from a stated denominator.
- State the analysis subset, `n`, and bold/underline conventions in the caption.

## Reconciliation

- Trace every cell to a script output in the provenance table.
- After any rerun, reconcile all table cells against prose, abstract, and figures.
- Never retype numbers from screenshots or old drafts; regenerate tables directly from scripts whenever possible.
