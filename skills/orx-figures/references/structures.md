# Diagram structures

**Answers:** which shape a diagram should take before anyone draws a box.

Left-to-right "input, model, output" is one structure among several, and the
wrong one whenever the contribution is a loop, a comparison, a dataset, or the
inside of a single module. Pick the structure from what the paper contributes,
then draw it with the rules in [diagram.md](diagram.md).

## Pick the structure

| The paper contributes | Main figure | Also consider |
| --- | --- | --- |
| A model, algorithm, loss, or training strategy | Overview, the template in [diagram.md](diagram.md) | Contrast with prior work |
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
| `ours` | The contribution, the only accented block |
| `muted` | Context that is needed but is not the point |
| `data` | A tensor, a file, or a single artifact |
| `examples` | A set of examples or documents, drawn as a flat stack of cards |
| `store` | Storage: an index, a database, a memory |
| `decision` | A test that routes or filters; label every outgoing edge |
| `human` | A step a person performs |
| `external` | Outside the system: the environment, a user, a third-party service |
| `flow` / `backflow` | Forward path / gradient, feedback, or teacher signal |
| `zone` / `stage` | Functional region / phase boundary; use one of the two per figure |
| `detail` with `zoom` | The enlarged inside of one block |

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
\begin{tikzpicture}[orx, node distance=5mm and 6mm]
  \node[muted] (emb) {Embed};
  \node[ours,  right=of emb] (mod) {Router};
  \node[muted, right=of mod] (ffn) {Experts};
  \draw[flow] (emb) -- (mod);
  \draw[flow] (mod) -- (ffn);

  \node[block, below=13mm of mod] (top) {Top-$k$};
  \node[block, left=of top]  (score) {Score\\$W h$};
  \node[block, right=of top] (norm)  {Softmax};
  \draw[flow] (score) -- (top);
  \draw[flow] (top) -- (norm);

  \begin{scope}[on background layer]
    \node[detail, fit=(score)(top)(norm)] (panel) {};
    \draw[zoom] (mod.south west) -- (panel.north west);
    \draw[zoom] (mod.south east) -- (panel.north east);
  \end{scope}
  \draw[flow] ([xshift=-6mm]panel.west |- score) -- node[edgelbl, above] {$h$} (score);
  \draw[flow] (norm) -- node[edgelbl, above, pos=0.75] {$g$} ([xshift=6mm]panel.east |- norm);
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
\begin{tikzpicture}[orx, node distance=9mm and 9mm]
  \node[block] (see)  {Perceive};
  \node[ours,  right=of see]  (plan) {Plan};
  \node[block, right=of plan] (act)  {Act};
  \node[store, above=8mm of plan] (mem) {Memory};
  \node[external, below=13mm of plan, minimum width=67mm] (env) {Environment};

  \draw[flow] (see)  -- node[edgelbl, above] {$s_t$} (plan);
  \draw[flow] (plan) -- node[edgelbl, above] {$\pi_t$} (act);
  \draw[flow, <->] (plan) -- (mem);
  \draw[flow] (act) -- node[edgelbl, right] {action $a_t$} (act |- env.north);
  \draw[backflow] (see |- env.north) -- node[edgelbl, left] {observation $o_{t+1}$} (see);

  \begin{scope}[on background layer]
    \node[zone, fit=(see)(plan)(act)(mem)] (agent) {};
  \end{scope}
  \node[stagelbl, anchor=north west] at (agent.north west) {Agent};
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
\begin{tikzpicture}[orx, node distance=5mm and 7mm]
  \node[data]  (xa) {Input};
  \node[block, right=of xa] (ea) {Encoder};
  \node[block, right=of ea] (ga) {Fixed\\gate};
  \node[data,  right=of ga] (ya) {Output};
  \draw[flow] (xa) -- (ea);
  \draw[flow] (ea) -- (ga);
  \draw[flow] (ga) -- (ya);

  \node[data,  below=13mm of xa] (xb) {Input};
  \node[block] (eb) at (ea |- xb) {Encoder};
  \node[ours]  (gb) at (ga |- xb) {Learned\\router};
  \node[data]  (yb) at (ya |- xb) {Output};
  \draw[flow] (xb) -- (eb);
  \draw[flow] (eb) -- (gb);
  \draw[flow] (gb) -- (yb);

  \node[panellbl, above=3mm of xa.north west, anchor=south west] {(a) Prior: one gate for every token};
  \node[panellbl, above=3mm of xb.north west, anchor=south west] {(b) Ours: one gate per token};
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
\begin{tikzpicture}[orx, node distance=9mm and 9mm]
  \node[examples]  (raw)  {Repositories};
  \node[block,    right=of raw]  (ext)  {Extract\\workflows};
  \node[decision, right=of ext]  (dup)  {Duplicate?};
  \node[human,    right=of dup]  (ann)  {Annotate\\(2 people)};
  \node[store,    right=of ann]  (set)  {Dataset};
  \node[muted,    below=of dup]  (out)  {Discarded};

  \draw[flow] (raw) -- (ext);
  \draw[flow] (ext) -- (dup);
  \draw[flow] (dup) -- node[edgelbl, above] {no} (ann);
  \draw[flow] (ann) -- (set);
  \draw[flow] (dup) -- node[edgelbl, right] {yes} (out);

  \coordinate[below=3mm of ann] (counts);
  \node[countlbl] at (raw |- counts) {$n$ = [XXX]};
  \node[countlbl] at (ext |- counts) {$n$ = [XXX]};
  \node[countlbl] at (ann |- counts) {$n$ = [XXX]};
  \node[countlbl] at (set |- counts) {$n$ = [XXX]};
\end{tikzpicture}
\end{document}
```

### Layered framework

One zone per responsibility, ordered so requests move in one direction. Put
stores at the bottom and anything the authors did not build in `external`.

```latex
% figs/system.tex: COLUMN
\begin{document}
\begin{tikzpicture}[orx, node distance=11mm and 7mm]
  \node[external] (user) {User};
  \node[block, right=of user] (api) {Planner};
  \node[external, right=of api] (llm) {LLM API};
  \node[ours,  below=of api]  (rank) {Reranker};
  \node[block, left=of rank]  (ret)  {Retriever};
  \node[block, right=of rank] (gen)  {Composer};
  \node[store, below=9mm of ret]  (idx) {Index};
  \node[store] (log) at (gen |- idx) {Traces};

  \draw[flow] (user) -- (api);
  \draw[flow, <->] (api) -- (llm);
  \draw[flow] (api.south) -- ++(0,-3.2mm) -| (ret.north);
  \draw[flow] (ret) -- (rank);
  \draw[flow] (rank) -- (gen);
  \draw[flow, <->] (ret) -- (idx);
  \draw[flow] (gen) -- (log);

  \begin{scope}[on background layer]
    \node[zone, fit=(ret)(rank)(gen)] (z) {};
  \end{scope}
  \node[stagelbl, below=0.5mm of z] {Retrieval};
\end{tikzpicture}
\end{document}
```

### Taxonomy

Siblings must answer the same question and must not overlap. Say in the caption
how works that fit two leaves were assigned. Accent a branch only when the
paper covers that branch. A tree deeper than three levels is a table.

```latex
% figs/taxonomy.tex: COLUMN
\begin{document}
\begin{tikzpicture}[orx,
    grow=right, level distance=29mm, edge from parent/.style={draw=black!45},
    edge from parent path={(\tikzparentnode.east) -- ++(3mm,0) |- (\tikzchildnode.west)},
    level 1/.style={sibling distance=18mm}, level 2/.style={sibling distance=9mm},
    every child node/.style={block, minimum width=20mm}]
  \node[block, minimum width=20mm] {Uncertainty}
    child {node {Epistemic}
      child {node {Ensembles}}
      child {node[ours, minimum width=20mm] {Evidential}}}
    child {node {Aleatoric}
      child {node {Quantile}}
      child {node {Mixture}}};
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
