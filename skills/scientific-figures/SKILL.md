---
name: scientific-figures
description: Make scientific figures in matplotlib or TikZ, from plots to method, system, pipeline, and taxonomy diagrams. Use when the user asks to plot results, draw a diagram or schematic, or add a figure to a paper, dissertation, or report.
---

A paper figure is an argument, not a data dump. It makes one claim that survives even if the reader skips the prose. Default matplotlib output misses that bar: sized for a screen, titled where a caption belongs, colored with cycles that collapse in grayscale, and rasterized where the paper expects vector.

## Non-negotiables

1. **Build at final print width.** Drawing 8 inches wide and shrinking into a 3.25-inch column shrinks tick labels to 3pt. Pick the document width (`COLUMN`, `TEXT`, `WIDE`, or a [venue width](#match-the-venue)) and include with `width=\linewidth` (a 1.0× no-op once sized right). Never draw oversized and shrink. TikZ diagrams go in at natural size, with no `width=`, once they fit that width. `WIDE` requires `figure*` in two-column layouts. In a single-column `figure`, it silently shrinks in half.
2. **Export vector.** Save PDF for `\includegraphics` plus SVG for preview. Rasterized plots blur when reviewers zoom; use PNG only for genuine rasters (photos, sample grids, pixel-resolution attention maps).
3. **Read real run data.** Load metrics from run logs or result files. Never plot memorized, rounded, or synthetic placeholder numbers.
4. **Let the caption be the title.** Omit `ax.set_title` on paper figures; it repeats the caption and wastes vertical space. Label subpanels `(a)`, `(b)`, unless the [venue](#match-the-venue) uses another form.
5. **Show uncertainty or state its absence.** One seed is an anecdote. Plot cross-seed intervals and state `n` in the caption; if only one run exists, write "single seed".
6. **Label axes with units.** "Loss" is clear; "step" without specifying optimizer steps vs. tokens is not.
7. **Stay colorblind- and grayscale-safe.** Use the style module's palettes; never `jet`, `rainbow`, or `hsv` (they invent visual artifacts). The default palette is colorblind-safe but several of its colors print as the same gray, so add `linestyles=True` for grayscale print.
8. **Use consistent sans-serif typography.** `use_style()` uses a Helvetica-metric sans that stays legible at 5–8pt tick sizes and matches Nature/Science conventions. Keep the same font across every figure and diagram; pass `use_style(family="serif")` only for math-heavy figures matching serif body text, or when the venue asks for serif.
9. **Never alter data for visual appeal.** Drop no points silently, draw no lines across missing observations, and never upsample images to imply extra detail. Keep raw data loading and every transform (filtering, aggregation, normalization, binning, smoothing, seed) inside the script for full reproducibility.

## One look for every figure

These rules cover plots, diagrams, and composites alike, so a document reads as one set:

- **Choose the figure by what it must prove.** Write that sentence first, then pick the plot type or [diagram structure](references/structures.md) that shows it. Do not default to a left-to-right pipeline or a bar chart.
- **Make it soft and flat.** Pale pastel regions on a white page, white cards or light fills with a thin border of the same hue, rounded corners, and dark arrows. The scaffold and the style module already set this look, so use their styles and do not restyle by hand. Never use 3D, blurred shadows, gradients, glow, textures, mascots, or emoji.
- **Never let style change content.** Solid or dashed, arrow direction, labels, and values stay exactly as the paper states them when a figure is polished.
- **Let color mean something.** A diagram uses two or three pastel hues to group phases, one accent for the contribution, and one color for feedback or gradients. A component or method keeps its color in every figure of the document.
- **Make one thing dominant.** The contribution gets the accent and the central path; supporting parts stay white or gray. Separate groups with white space and pale zones, not with outlines.
- **Use two text sizes at most,** plus bold for panel labels. Keep text horizontal, except the y-axis label.
- **Use icons only for meaning.** Single-color vector glyphs about as tall as the text, always with a label, at most one per block.
- **Label with short nouns** in the document's language, using the exact terms and symbols of the text. Explanations go in the caption.
- **Route lines around content.** No arrow, leader, or curve passes through text or a block.
- **Draw it, do not generate it.** Use an image-generation model only when the user asks for one: its output is raster and can invent labels, equations, and connections.

## Honest encoding

Check before coding (figure references repeat type-specific rules):

- **Missing ≠ zero.** Distinguish missing, zero, censored, and excluded values via gaps, explicit colors, or markers explained in the caption.
- **Scale area, not radius** for 2D/3D marks; never use decorative 3D.
- **Avoid dual axes.** Prefer stacked aligned panels; if a twin axis is unavoidable, justify units and never tune limits to imply correlation.
- **Document binning and smoothing** (edges, bandwidth, window) and check that claims hold under alternative settings.
- **Match color normalization to data:** `TwoSlopeNorm`/`CenteredNorm` for signed data around a reference value (e.g., zero, the baseline, or the control), `LogNorm` only for positive multi-decade data, `BoundaryNorm` for discrete categories. Set explicit `bad` colors (`cmap.with_extremes(bad="#777777")`) and share limits across compared panels.
- **Never rely on color alone.** Pair with markers, line styles, hatching, or direct labels.
- **Images:** preserve originals, disclose whole-image adjustments, and include a scale bar.

## Set up once per project

Vendor the style module alongside figure scripts so figures stay reproducible after this session (`<scientific-figures>` is this skill's directory):

```sh
mkdir -p figs && cp <scientific-figures>/assets/orx_figstyle.py figs/orx_figstyle.py
```

Copy it next to any script in another directory so imports resolve cleanly, and verify the copy is non-empty.

Run scripts with `uv` in a throwaway environment so nothing pollutes the project environment:

```sh
uv run --no-project --with matplotlib --with numpy python figs/loss_curve.py
```

Add `--with` flags for extra packages (`--with pandas`, `--with scipy`, `--with seaborn`), or run `uv run --no-project figs/loss_curve.py` when the script carries inline dependency metadata. Run plots that import project code in the project environment. Never `pip install` into the project or create `.venv-figs`.

## Match the venue

Plain `use_style()` is the default. Add an option only when the venue or the document calls for it, and use the same options in every figure of the document:

| Need | Call |
| --- | --- |
| IEEE paper: 8pt serif, one line style per color | `use_style(venue="ieee")`, width `IEEE_COLUMN` or `IEEE_WIDE` |
| Nature paper: 7pt sans | `use_style(venue="nature")`, width `NATURE_COLUMN` or `NATURE_WIDE`, bold `a`, `b` via `panel_labels(axes, labels=["a", "b"])` |
| Grayscale print | `linestyles=True`; for up to 3 series, also `palette="high-contrast"`, whose three colors differ in lightness |
| 7 to 9 series that cannot be split into panels | `palette="muted", linestyles=True` |
| Bars or areas for up to four roles | `**soft("blue")`, `"orange"`, `"green"`, `"neutral"` in the bar call: light fill, dark outline, and a hatch on orange and green |
| Fills behind black text | `palette="light"` |
| Framed axes with inward and minor ticks (physics, engineering) | `boxed=True` |
| TikZ diagram next to serif plots, IEEE included | In the scaffold, load `tgtermes` and `newtxmath` instead of `tgheros` and set `\orxfont` to `\rmfamily`; for grayscale print, add `zoneline` to each zone |
| Text and math identical to a LaTeX body in Computer Modern | `family="serif", usetex=True` |

- With a venue set, the audit accepts only that venue's widths. Pass the width explicitly to `figure()` and `figure_grid()`, because their defaults stay `COLUMN` and `TEXT`.
- `palette="bright"` and `palette="vibrant"` are colorblind-safe alternatives with 6 colors. Keep the default when the document also has TikZ diagrams, whose accent is its blue.
- The palette only sets the color cycle. For explicit colors, index `PALETTES["muted"]` instead of `PALETTE`.
- `usetex=True` needs a local `latex` and `dvipng`, embeds Type 1 fonts, and turns SVG text into outlines. Do not use it for Nature, which asks for TrueType fonts and no outlined text. Escape `%`, `_`, and `&` in labels.
- On a categorical axis with `boxed=True`, call `ax.tick_params(axis="x", which="minor", bottom=False, top=False)`, since ticks between categories mean nothing.

## Where the figure goes

Save scripts and outputs in `figs/` beside the document source (`figs/loss_curve.py` → `figs/loss_curve.pdf`, `figs/loss_curve.svg`) so `\includegraphics` resolves relative to `.tex`. Without a document, write to `figs/` at the project root (or a user-specified path) and return the path.

Never leave finished figures or scripts only in `/tmp`. Scratch logs belong in `/tmp`, reproducible scripts do not.

For plots, build at print width **and** include with `width=\linewidth`:

```latex
\begin{figure}[t]          % figure* for a WIDE figure in a two-column paper
  \centering
  \includegraphics[width=\linewidth]{figs/loss_curve.pdf}
  \caption{Validation loss over training, mean of 5 seeds with 95\% intervals.}
  \label{fig:loss}
\end{figure}
```

Sized right, `width=\linewidth` scales by 1.0 while protecting against narrower venue columns. It cannot save an oversized canvas: a 15-inch plot shrunk to 5.5 inches turns 11pt ticks into illegible 4pt type.

## Write the caption with the figure

Write the caption alongside the script, not after drafting prose. Lead with a **short bold takeaway, followed by the details needed to trust it**:

```latex
\caption{\textbf{LPO reaches the reward plateau in a third of the compute.}
Held-out reward against training compute for LPO and two baselines; mean of 5
seeds, bands are 95\% intervals. The dotted line is the pretrained model.}
```

- **Lead with the finding, not the setup.** "Training curves for LPO and baselines" just repeats the axes.
- **Make the figure standalone.** A reader skipping Section 4 should still grasp the claim.
- **Include method details:** seed count, interval/bar definition, smoothing, normalization, fitted vs. excluded points, and whether frontiers are measured or guides.
- **Disclose omissions:** single seed, truncated axis, or terminated runs.
- **Never restate axis labels** or duplicate the caption in an axes title.

Aim for ~25–40 words for a single-panel figure, plus one clause per subpanel in multi-panel figures.

## Multi-panel figures

- **Label every panel** `(a)`, `(b)`, …, or in the venue's form, at top-left (`panel_labels()`) so prose cites "Fig. 2b" rather than fragile spatial positions.
- **Share scales for shared metrics** (`sharey=True`) with a single shared axis label; mismatched ranges across panels mislead like truncated bars.
- **Use one shared legend** below the panels or outside the last panel.
- **Order panels with the narrative** (left-to-right, top-to-bottom) so `(a)` is discussed first.
- **Split unrelated plots into separate figures.** If panels do not back one claim, they belong apart.

Build multi-panel layouts with `figure_grid(nrows, ncols, width=TEXT, sharey=True)` to size the entire grid to final print width.

## Read the matching reference(s)

Choose by the question answered, not the chart type you pictured:

| Question answered | Reference |
| --- | --- |
| How a metric evolves over training and whether gaps exceed seed noise | [references/curves.md](references/curves.md) |
| How performance scales and what the trend predicts | [references/scaling.md](references/scaling.md) |
| Which method wins across benchmarks or which ablated component matters | [references/comparison.md](references/comparison.md) |
| Trade-offs (reward vs. KL, quality vs. cost or latency) | [references/pareto.md](references/pareto.md) |
| 2D grids, confusion matrices, or hyperparameter sweeps | [references/matrix.md](references/matrix.md) |
| What a method, system, dataset, loop, or field looks like | [references/structures.md](references/structures.md) to choose the structure, then [references/diagram.md](references/diagram.md) to draw it |

Read only the matching reference(s) (located at `references/<name>.md` beside this file; mixed multi-panel figures may need more than one). Figures outside these types (photos, sample grids, maps) still obey the non-negotiables, the shared look, and the style module.

## Before you hand it over

- **Check the `save()` audit line.** It verifies print width, Type 42 font embedding, stray titles, missing axis labels, text under 5pt, text collisions, and clipped text. Fix everything until it prints `clean`.
- If the audit flags missing publication fonts, report it to the user rather than installing fonts unasked.
- Reference-line and data labels often collide with ticks on some ranges, so reposition them or adjust limits (`backgroundcolor="white"` masks lines behind text, not text-on-text collisions).
- Inspect the PDF at 100% print size: if tick labels strain on screen, they fail in print.
- Confirm: all axes labeled with units, zero stray `ax.set_title`, caption claim visible without prose, uncertainty + `n` shown, no orphan legend entries, and script reproduces cleanly from scratch.
- **Verify venue rules against the live author guide** (exact journal, article type, submission stage) rather than guessing DPI, format, width, or font rules; note anything unverified.
- **Web or slides:** include alt text (plus a long description or data table for complex figures) and an opaque background unless transparency is explicitly needed.
