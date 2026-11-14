# Tables

Plots and method diagrams belong to the `orx-figures` skill. This file covers tables and how every display reconciles with the text.

## When to use a table

- Use prose for a few directly relevant values.
- Use a table when exact values or comparisons across several dimensions matter.
- Use a figure when the pattern, distribution, or trend matters.
- Do not repeat the same numbers in prose, a table, and a figure.

## Table rules

- `booktabs` only: `\toprule`, `\midrule`, `\bottomrule`. No vertical rules.
- Never `\resizebox` or `\scalebox` a table: it scales the font away from the body size. Cut columns, abbreviate headers and define them in a note, or use `table*` instead.
- Put units and scale in the header or caption (`Time (s)`, `MAE ($\times 10^{-3}$)`), not in every cell.
- Report intervals in one format everywhere: `estimate [low, high]`, and say in the caption what the interval is (e.g. 95% bootstrap CI over repositories).
- Keep precision consistent with the measurement within a column.
- Distinguish zero, missing, not measured, and not applicable, and define each symbol in a note.
- Percentages must be recomputable from the denominator shown or stated.
- The caption states the analysis subset, the n, and what bold or underline means.

## Reconciliation

- Every cell traces to a script output in the provenance table.
- After any rerun, compare every table cell with the prose, the abstract, and the figures that report the same quantity.
- Never retype a number from a screenshot or an older draft. Regenerate the table from the script output when the project has a script for it.
