# Drawing diagrams (TikZ)

**Answers:** what the method *is* — the pipeline, the architecture, where the
contribution sits in it.

Choose the structure first in [structures.md](structures.md): an overview like
the template below is one option among several. The rules here apply to all.

Draw schematics in TikZ. It is vector, its text is set by the same engine as
the paper, it diffs in git, and a reviewer's "move the loss term" is a one-line
edit rather than a redraw. Keep the division clean: **TikZ for schematics,
matplotlib for data.** A bar chart in pgfplots is a second plotting stack to
maintain for no gain.

Whatever draws it, the diagram must be genuinely vector (a PDF, not a PNG of a
canvas) and built at the width it will print at — the same two rules every
figure here obeys. Within that, TikZ is a recommendation rather than the
prevailing habit: most ML papers ship diagrams exported from a drawing tool.
Choose the drawing tool when the diagram is heavily illustrative; choose TikZ
when it is boxes, arrows, and symbols, which is most method figures.

## Build it from the shared scaffold

`assets/orx-tikz-preamble.tex` defines the zone, card, arrow, and icon styles,
with the same hues as the soft fills in the plots. The path is relative to the
`orx-figures` skill directory. Copy it as the head of the figure's `.tex`:

```sh
mkdir -p figs && cp <orx-figures>/assets/orx-tikz-preamble.tex figs/method.tex
```

A `.tex` in the working tree compiles where it sits, so `figs/method.tex`
produces `figs/method.pdf` next to it, ready for `\includegraphics`:
`pdflatex -interaction=nonstopmode -output-directory=figs figs/method.tex`.

## Position relatively, always

Use the `positioning` library — `right=of encoder`, `below=4mm of loss` — and
never absolute coordinates. A diagram built from absolute coordinates has to be
rebuilt every time a box gets a longer name; one built from relative positions
reflows. This is the difference between a diagram you will update after review
and one you will not.

Keep every arrow horizontal or vertical. `left=of` spaces box edges, so boxes of
different widths in two rows end up with offset centers and a slanted arrow
between them. Place the second row under the first one's centers instead:
`\node[block] (train) at (model |- set) {Retrain};`.

## Zones, cards, and one accent

This is what makes a diagram inviting and still precise. Every part is a named
style in the scaffold, so do not restyle nodes by hand.

- **Group phases in pale zones.** One `zone` per phase, with no outline, at
  least 5 mm of white between zones, and a numbered bold title (`znum`,
  `ztitle`) at its top left. Use two or three hues, never more. Inputs shared by
  the whole method stay outside the zones.
- **Put white cards on the zones.** `block=blue` inside `zone=blue` gives a white
  card with a border of the same hue. White against the pale fill is what makes
  the modules stand out, so do not fill ordinary blocks.
- **Accent only the contribution.** `ours` is filled, bold, and has the heavier
  border. Its zone is blue. A figure where five blocks are filled does not show
  which one is new.
- **Choose hues that survive color blindness.** Blue beside orange and neutral
  beside orange are the safe pairs. For three phases use green, blue, orange in
  that order, never orange beside green. The title and number carry the identity
  when the color does not.
- **Keep the main path on one row** or one column. Inputs, checks, and memory
  sit on a second row.
- **Give each edge type one meaning.** `flow` is the forward path, `aux` is a
  side input or skip connection, `backflow` is feedback or a gradient. Solid and
  dashed are content: never change them, or drop an arrow, for looks.
- **Shape carries type.** Each scaffold style has one meaning, listed in
  [structures.md](structures.md#what-each-shape-means).
- **For theory papers and grayscale print,** use `zone` in neutral only, or add
  `zoneline`, since all the pale fills print as nearly the same gray.

## Icons

An icon helps when it is faster to read than its label: a document, a query, a
database, a frozen or trained state.

- Use `fontawesome5` glyphs through `\orxicon` and `badge`. They are vector,
  one color, and about as tall as the text.
- Keep the label under the icon. Explain a `badge` in a one-line `note` below
  the figure or in the caption.
- A `badge` covers about 2 mm of its block's corner. When the label reaches that
  far, widen the block with `minimum width=20mm`.
- Use one icon per idea and at most one per block. Leave out mascots, emoji,
  3D objects, and decoration.
- Check that the field reads the icon the same way: a snowflake means frozen
  weights to an ML reader, and may mean cold to others.

## Sizing, and the `scale` trap

`\begin{tikzpicture}[scale=0.8]` scales the *coordinates* and not the node
text, so the boxes close in on labels that stay the same size until they
collide. `transform shape` scales text too — and then the text is smaller than
the caption, which is the thing you were told not to do.

Build the diagram at the width it will be printed. If it comes out too wide,
shorten labels, stack the layout, or drop a stage. Do not scale it down, and do
not lean on `width=\linewidth` to shrink a diagram drawn wider — that is the
rescue-by-scaling this whole rule exists to prevent. Check the compiled PDF's
actual width before including it.

## Label the edges

Tensor shapes, losses, and dimensionalities on the arrows (`edgelbl`) are the
cheapest readability win available: a reader who can follow the shapes can
reconstruct the method without the prose. `$B\times T\times d$` on an edge
replaces a sentence in Section 3.

Put the label beside the line, never on it: `above` or `below` on a horizontal
segment, `left` or `right` on a vertical one. On an elbow (`-|`, `|-`), `pos`
below 0.5 is the first segment and above 0.5 the second, so check which one the
label landed on.

## Traps

| Trap | Fix |
| --- | --- |
| `scale=0.7` to make it fit | Rebuild at the target width; shorten labels |
| Absolute `\node at (3.4, -1.2)` | `positioning`: `right=of prev` |
| A title node inside the picture | The caption is the title; delete it |
| Every box a different color | One accent for the contribution, neutral for the rest |
| `\tikzexternalize`, `pgfplots` externalization, `minted` | Unavailable — the document is compiled with `-no-shell-escape` |
| Arrows that cross with no reason | Reorder nodes; a crossing should mean something |
| Diagram fonts smaller than the caption | `\footnotesize` for nodes, `\scriptsize` for edge labels, nothing below |

## Template

`figs/method.tex` — the shared scaffold followed by the picture:

```latex
% ... contents of orx-tikz-preamble.tex above this line ...

\begin{document}
\begin{tikzpicture}[orx]
  % main path
  \node[block=green] (enc) {Encoder};
  \node[store=green, right=of enc] (idx) {Index};
  \node[block=blue, right=12.5mm of idx] (ret) {Retriever\\\orxsub{top-$k$}};
  \node[ours, right=of ret] (rer) {Reranker};
  \node[block=orange, right=12.5mm of rer] (gen) {Generator};
  \node[artifact=orange, right=of gen] (ans) {\orxicon{orange}{\faCheckCircle[regular]}\\Answer $\hat{y}$};
  % inputs and checks
  \node[artifact=green, below=of enc] (docs) {\orxicon{green}{\faCopy[regular]}\\Corpus};
  \node[artifact=blue, below=of ret] (q) {\orxicon{blue}{\faCommentDots[regular]}\\Query $q$};
  \node[block=orange, below=of gen] (ver) {Verifier};

  \foreach \n/\hue/\first/\name in {1/green/enc/Index, 2/blue/ret/Retrieve, 3/orange/gen/Generate} {
    \node[znum=\hue, above=2mm of \first.north west, anchor=south west] (n\n) {\n};
    \node[ztitle=\hue, anchor=base west] (t\n) at ([xshift=1.2mm]n\n.base east) {\name};
  }

  \draw[flow] (docs) -- (enc);
  \draw[flow] (enc) -- (idx);
  \draw[flow] (idx) -- (ret);
  \draw[flow] (q) -- (ret);
  \draw[flow] (ret) -- (rer);
  \draw[flow] (rer) -- (gen);
  \draw[flow] (gen) -- (ans);
  \draw[flow] (gen) -- (ver);
  \draw[backflow] (ver.west) -| node[edgelbl, pos=0.39, above, text=orxfeedback] {reject} (rer.south);

  \node[badge=green] at (enc.north east) {\faSnowflake[regular]};
  \node[badge=blue] at (rer.north east) {\faFire};
  \node[badge=orange] at (gen.north east) {\faSnowflake[regular]};

  \begin{scope}[on background layer]
    \node[zone=green, fit=(n1)(enc)(idx)(docs)(enc.west |- ver.south)] (z1) {};
    \node[zone=blue, fit=(n2)(ret)(rer)(q)(ret.west |- ver.south)] (z2) {};
    \node[zone=orange, fit=(n3)(gen)(ans)(ver)] (z3) {};
  \end{scope}
  \node[note, below=1.5mm of z1.south west, anchor=north west]
    {\faSnowflake[regular]\, frozen\qquad \faFire\, trained};
\end{tikzpicture}
\end{document}
```

`standalone` crops the PDF to the drawing, so the drawing sets the width: the
template above compiles to about 383pt (5.3in), which fits a single-column
paper, or `figure*` in a two-column one. Check that `pdfinfo figs/method.pdf`
reports at most the target: 234pt for `COLUMN`, 396pt for `TEXT`, 486pt for
`WIDE`, 252pt or 516pt for IEEE, 252pt or 519pt for Nature.

Include it at its natural size. Unlike a plot, a diagram rarely fills the exact
width, and `width=\linewidth` would enlarge its text past the other figures:

```latex
\begin{figure}[t]          % figure* for a WIDE figure in a two-column paper
  \centering
  \includegraphics{figs/method.pdf}
  \caption{\textbf{Only the reranker is trained.} It reorders the $k$ retrieved
  passages; the verifier sends rejected answers back to it.}
  \label{fig:method}
\end{figure}
```

To put the picture inline instead, move the `tikz` and `fontawesome5` packages, the
`\usetikzlibrary{...}` line, and the `\definecolor` and `\tikzset` blocks into
the paper's preamble with the `\newcommand` lines, then `\input` the
`tikzpicture` body. Miss the libraries
and the paper stops compiling: `trapezium`, `Stealth`, `fit=`, and
`on background layer` each come from one of them. Do **not** carry
`\familydefault` across: the sans face rides in the styles through `\orxfont`
and touches nothing outside the picture.

## Checklist

- [ ] Every node placed with `positioning`, no absolute coordinates.
- [ ] Exactly one accented element, and it is the contribution.
- [ ] One flow direction; non-forward edges styled as such.
- [ ] Edges labeled with shapes or quantities where helpful.
- [ ] No `scale=`; the compiled PDF is already the target width.
- [ ] No title node; the caption carries the explanation.
- [ ] It compiles, and you have looked at the PDF.
