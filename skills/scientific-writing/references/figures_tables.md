# Tables

Plots and diagrams belong to `scientific-figures`. This guide covers tables and keeping displays consistent with prose.

## When to use a table

- Prose for a handful of values.
- Table when exact numbers or multi-dimensional comparisons matter.
- Figure when patterns, distributions, or trends matter.
- Never repeat the same numbers across prose, table, and figure.

## Table rules

- Run `scripts/tex_lint.py <dir>`: it enforces `booktabs`, no vertical rules, and no `\resizebox`. When a table is too wide, trim columns, abbreviate headers with notes, or span `table*`.
- Place units and scales in headers or captions (`Time (s)`, `MAE ($\times 10^{-3}$)`), not every cell.
- Format intervals consistently (`estimate [low, high]`) and define them in the caption (e.g., 95% bootstrap CI over repositories).
- Keep decimal precision uniform within each column and justified by measurement accuracy.
- Distinguish zero, missing, unmeasured, and not applicable, defining each symbol in a note.
- Make every percentage recomputable from a stated denominator.
- State the analysis subset, `n`, and bold/underline conventions in the caption.

## Reconciliation

- After any rerun, reconcile all table cells against prose, abstract, and figures.
- Never retype numbers from screenshots or old drafts; regenerate tables directly from scripts whenever possible.
