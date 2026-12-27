# Diagram structures

**Answers:** which shape a diagram should take before anyone draws a box.

Left-to-right "input, model, output" is one structure among several, and the
wrong one whenever the contribution is a loop, a comparison, a dataset, or the
inside of a single module. Pick the structure from what the paper contributes,
then draw it with the rules in [diagram.md](diagram.md).

## Pick the structure

| The paper contributes | Main figure | Also consider |
| --- | --- | --- |
| A model, algorithm, loss, or training strategy in phases, with or without feedback | Overview, the template in [diagram.md](diagram.md) | Contrast with prior work |
| An explanation or a change inside one module | [Zoom-in](#zoom-in) | Contrast before and after |
| A dataset or benchmark | [Construction pipeline](#construction-pipeline) | [Taxonomy](#taxonomy) of the tasks |
| A system with several cooperating parts | [Layered framework](#layered-framework) | Overview of one request |
| An agent, a robot, active learning, or RLHF | [Closed loop](#closed-loop) | Zoom-in on the new phase |
| A method applied to another field | Overview whose first and last stages are that field's own data and validation | Construction pipeline |
| A survey or position | [Taxonomy](#taxonomy) | A comparison table, owned by `scientific-writing` |
| An empirical regularity | A plot, not a diagram: [scaling.md](scaling.md) or [curves.md](curves.md) | [matrix.md](matrix.md) for the design |

C4 and UML diagrams of software belong to `engineering-docs`.

## Before drawing

1. **Read the method section, not only the abstract.** An abstract reports
   results; boxes drawn from it are guesses. When the modules or their
   connections are not in the sources, ask for them.
2. **Write the one sentence the figure must prove.** It becomes the bold lead
   of the caption, and the element it names becomes the accent.
3. **List nodes and edges as text first.** Every node and edge must trace to a
   sentence, an equation, or the code. Use the paper's exact names and symbols.
4. **Cut to the budget.** A one-column figure holds 5 to 7 main blocks and up
   to 10 arrows; a full-width figure holds 8 to 12 blocks and up to 18 arrows.
   Beyond that, merge supporting blocks into one `muted` block or split the
   figure into panels.

## What each shape means

Use the scaffold styles for these meanings only, and the same way in every
diagram of the document:

| Style | Meaning |
| --- | --- |
| `block` | A computation or module |
| `ours` | The contribution, the only block with both a fill and an accent border |
| `muted` | Context that is needed but is not the point |
| `data` | A tensor, a file, or a single artifact |
| `examples` | A set of examples or documents, drawn as a flat stack of cards |
| `artifact` | An input or output drawn as an icon over its label |
| `store` | Storage: an index, a database, a memory |
| `decision` | A test that routes or filters; label every outgoing edge |
| `human` | A step a person performs |
| `external` | Outside the system: the environment, a third-party service |
| `head` | The root or a branch of a tree |
| `op` | An operator on a line, such as a sum or a product |
| `zone` with `znum`, `ztitle` | A phase or a functional region |
| `stage` | A dashed scope that crosses zones, such as "trained end to end"; label it with a `note` |
| `badge` | The state of a block, such as frozen or trained |
| `flow`, `aux`, `backflow` | Forward path; side input or skip; feedback or gradient |

Most styles take a hue: `block=blue`, `zone=orange`. Without one they are
neutral.

## Templates

Each block below goes after the shared scaffold, as in
[diagram.md](diagram.md), and fits the width named in its first line.
Replace every label with one from the paper.

### Zoom-in

The upper row keeps the whole model small and neutral so the reader knows where
the module sits. The panel shows its operations in order. The panel must have
the same inputs and outputs as the block it enlarges.

```latex
% figs/mechanism.tex: COLUMN
\begin{document}
\begin{tikzpicture}[orx]
  \node[muted] (emb) {Embed};
  \node[ours,  right=of emb] (mod) {Router};
  \node[muted, right=of mod] (ffn) {Experts};
  \draw[flow] (emb) -- (mod);
  \draw[flow] (mod) -- (ffn);

  \node[block=blue, below=15mm of mod] (top) {Top-$k$};
  \node[block=blue, left=of top]  (score) {Score\\\orxsub{$W h$}};
  \node[block=blue, right=of top] (norm)  {Softmax};
  \node[ztitle=blue, above=2mm of score.north west, anchor=south west] (t) {Inside the router};
  \draw[flow] (score) -- (top);
  \draw[flow] (top) -- (norm);

  \begin{scope}[on background layer]
    \node[zone=blue, fit=(t)(score)(top)(norm)] (panel) {};
    \draw[zoom] (mod.south west) -- ([xshift=4pt]panel.north west);
    \draw[zoom] (mod.south east) -- ([xshift=-4pt]panel.north east);
  \end{scope}
  \draw[flow] ([xshift=-7mm]score.west) -- node[edgelbl, above, pos=0.3] {$h$} (score);
  \draw[flow] (norm) -- node[edgelbl, above, pos=0.6] {$g$} ([xshift=7mm]norm.east);
\end{tikzpicture}
\end{document}
```

### Closed loop

The loop must visibly close. Put the phases on the cycle in order, keep the
environment outside the agent, and label the two edges that cross the boundary
with what is observed and what is done.

```latex
% figs/loop.tex: COLUMN
\begin{document}
\begin{tikzpicture}[orx, node distance=7mm and 8mm]
  \node[block=blue] (see) {Perceive};
  \node[ours, right=of see] (plan) {Plan};
  \node[block=blue, right=of plan] (act) {Act};
  \node[store=blue, above=of plan] (mem) {Memory};
  \node[ztitle=blue, anchor=north west] (t) at (see.west |- mem.north) {\orxicon{blue}{\faRobot}\; Agent};

  \begin{scope}[on background layer]
    \node[zone=blue, fit=(t)(see)(plan)(act)(mem)] (agent) {};
  \end{scope}
  \node[external=orange, below=17mm of plan, minimum width=64.3mm] (env)
    {\orxicon{orange}{\faGlobeAmericas}\; \textbf{Environment}};

  \draw[flow] (see) -- node[edgelbl, above] {$s_t$} (plan);
  \draw[flow] (plan) -- node[edgelbl, above] {$\pi_t$} (act);
  \draw[flow, <->] (plan) -- (mem);
  \draw[flow] (act) -- node[edgelbl, left, pos=0.55] {action $a_t$} (act |- env.north);
  \draw[backflow] (see |- env.north) -- node[edgelbl, right, pos=0.45, text=orxfeedback] {observation $o_{t+1}$} (see);
\end{tikzpicture}
\end{document}
```

### Contrast

Draw both sides with the same blocks in the same places, so the only visual
difference is the real one. State the prior method neutrally: no crosses,
warning signs, or red. Name it by its citation in the caption.

```latex
% figs/contrast.tex: COLUMN
\begin{document}
\begin{tikzpicture}[orx]
  \node[artifact] (xa) {Input};
  \node[block, right=of xa] (ea) {Encoder};
  \node[block, right=of ea] (ga) {Fixed\\gate};
  \node[artifact, right=of ga] (ya) {Output};
  \draw[flow] (xa) -- (ea);
  \draw[flow] (ea) -- (ga);
  \draw[flow] (ga) -- (ya);
  \node[ztitle, above=6mm of xa.north west, anchor=south west] (ta) {(a) Prior: one gate for every token};

  \node[artifact=blue, below=19mm of xa] (xb) {Input};
  \node[block=blue] (eb) at (ea |- xb) {Encoder};
  \node[ours] (gb) at (ga |- xb) {Learned\\router};
  \node[artifact=blue] (yb) at (ya |- xb) {Output};
  \draw[flow] (xb) -- (eb);
  \draw[flow] (eb) -- (gb);
  \draw[flow] (gb) -- (yb);
  \node[ztitle=blue, above=6mm of xb.north west, anchor=south west] (tb) {(b) Ours: one gate per token};

  \begin{scope}[on background layer]
    \node[zone, fit=(ta)(xa)(ga)(ya)] {};
    \node[zone=blue, fit=(tb)(xb)(gb)(yb)] {};
  \end{scope}
\end{tikzpicture}
\end{document}
```

### Construction pipeline

Print the item count after every stage, taken from the logs or the dataset
card, so the reader can recompute what each filter removed. Name the filter
rule in the diamond and say where rejected items go. For an evaluation
pipeline, keep the same layout and end in the metric and its aggregation.

```latex
% figs/dataset.tex: TEXT
\begin{document}
\begin{tikzpicture}[orx]
  \node[examples=green] (raw) {Repositories};
  \node[block=green, right=of raw] (ext) {Extract\\workflows};
  \node[decision=blue, right=13mm of ext] (dup) {Duplicate?};
  \node[human=orange, right=13mm of dup] (ann) {Annotate\\\orxsub{2 people}};
  \node[store=orange, right=of ann] (set) {Dataset};
  \node[muted, below=6mm of dup] (out) {Discarded};

  \draw[flow] (raw) -- (ext);
  \draw[flow] (ext) -- (dup);
  \draw[flow] (dup) -- node[edgelbl, above] {no} (ann);
  \draw[flow] (ann) -- (set);
  \draw[flow] (dup) -- node[edgelbl, right] {yes} (out);

  \coordinate (counts) at ([yshift=-4mm]ext.south);
  \foreach \stage in {raw, ext, ann, set} \node[note] at (\stage |- counts) {$n$ = [XXX]};

  \coordinate (top) at ([yshift=4.5mm]dup.north);
  \foreach \n/\hue/\first/\name in {1/green/raw/Collect, 2/blue/dup/Filter, 3/orange/ann/Label} {
    \node[znum=\hue, anchor=south west] (n\n) at (\first.west |- top) {\n};
    \node[ztitle=\hue, anchor=base west] (t\n) at ([xshift=1.2mm]n\n.base east) {\name};
  }
  \begin{scope}[on background layer]
    \node[zone=green, fit=(n1)(raw)(ext)(ext |- out.south)] {};
    \node[zone=blue, fit=(n2)(dup)(out)] {};
    \node[zone=orange, fit=(n3)(ann)(set)(set |- out.south)] {};
  \end{scope}
\end{tikzpicture}
\end{document}
```

### Layered framework

One zone per responsibility, ordered so requests move in one direction. Put
stores at the bottom and anything the authors did not build in `external`,
outside every zone.

```latex
% figs/system.tex: COLUMN
\begin{document}
\begin{tikzpicture}[orx]
  \node[block=blue] (ret) {Retriever};
  \node[ours, right=of ret] (rank) {Reranker};
  \node[block=blue, right=of rank] (gen) {Composer};
  \node[ztitle=blue, above=2.5mm of rank] (t) {Service};

  \node[artifact, above=14mm of ret] (user) {\orxicon{neutral}{\faUser}\\User};
  \node[external] (llm) at (gen |- user) {LLM API};
  \node[store=orange, below=10mm of ret] (idx) {Index};
  \node[store=orange] (log) at (gen |- idx) {Traces};
  \node[ztitle=orange] (s) at (rank |- idx) {Storage};

  \draw[flow] (user) -- node[edgelbl, right, pos=0.25] {query} (ret);
  \draw[flow] (ret) -- (rank);
  \draw[flow] (rank) -- (gen);
  \draw[flow, <->] (gen) -- (llm);
  \draw[flow] (idx) -- (ret);
  \draw[aux] (gen) -- (log);

  \begin{scope}[on background layer]
    \node[zone=blue, fit=(t)(ret)(gen)] {};
    \node[zone=orange, fit=(idx)(log)] {};
  \end{scope}
\end{tikzpicture}
\end{document}
```

### Taxonomy

Siblings must answer the same question and must not overlap. Say in the caption
how works that fit two leaves were assigned. Give each branch one hue, and use
`ours` only for the leaf the paper covers. A tree deeper than three levels is a table.

```latex
% figs/taxonomy.tex: COLUMN
\begin{document}
\begin{tikzpicture}[orx,
    grow'=right, level distance=28mm,
    edge from parent/.style={draw=orxaux, line width=0.6pt, rounded corners=2pt},
    edge from parent path={(\tikzparentnode.east) -- ++(4mm,0) |- (\tikzchildnode.west)},
    level 1/.style={sibling distance=22mm}, level 2/.style={sibling distance=11mm},
    every node/.append style={minimum width=20mm}]
  \node[head] {Uncertainty}
    child {node[head=blue] {Epistemic}
      child {node[block=blue] {Ensembles}}
      child {node[ours] {Evidential}}}
    child {node[head=orange] {Aleatoric}
      child {node[block=orange] {Quantile}}
      child {node[block=orange] {Mixture}}};
\end{tikzpicture}
\end{document}
```

## Composite figures

- One panel leads: give it the largest area and make it (a).
- Draw the schematic in TikZ and the plots in matplotlib as separate PDFs, each
  at its final width, and join them with `subfigure` or `minipage`. Label the
  panels in LaTeX so letters keep one size and font.
- A component keeps one color across the schematic and the plots.

## Before handing over

Render the PDF to an image and look at it: compiling does not catch an arrow
that passes through a label or a block. Then cover the caption and check that
the figure alone still shows what is new.
