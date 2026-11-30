# ABNT LaTeX (UFCdoc)

Load only for a document written in PT-BR under ABNT: a dissertação, tese, TCC, or relatório.

Reference implementation: `~/Projects/personal/tex-ufc-gtel-abnt` (class `UFCdoc`, built on `memoir`).
Command reference: its `docs/COMANDOS.md`. Read that before inventing a macro — the class already
covers most ABNT elements. Live use: `~/Projects/mestrado/dissertacao-workspace/dissertacao-v4`.

Norms the class targets: NBR 14724:2024, 6023:2018, 6024:2012, 6027:2012, 6028:2021, 10520:2023,
and the UFC guide (Resolução nº 17/CEPE, 2022).

## Language

Document language = `idioma=` class option (default `portugues`). Every caption, table header, axis
label, algorithm keyword, and figure text follows it. A new figure or label in English inside a PT-BR
document is a bug. Decimal comma in prose (`15,1\%`, `23.708`), `{,}` inside math (`$1{,}6$`).

## Citations — numeric system only

The class supports only `abnt-numeric` (no author-date). Do not load another biblatex style.

- `~\cite{key}` → `[n]`; `\cites{a}{b}` for several; `\cite[p.~6]{key}` for a page.
- Short direct quote (≤ 3 lines): inline, in quotes, with page.
- Long direct quote (> 3 lines): `\begin{citacao} ... \cite[p.~6]{key}.\end{citacao}` — no quotes.
- References: `\addbibresource{addons/<file>.bib}` in `preamble.tex`, printed by `\printbibliography`.
  Build uses biber. Never hand-write a reference list.
- Every number, year, or claim attributed to a source must come from a `.bib` entry you can point to.
  No source → find one or cut the claim. Never fill it from memory.

## Siglas and symbols

Defined in `addons/acronyms.tex` and `addons/symbols.tex` (loaded by `preamble.tex`):

```latex
\acro{PDF}{Portable Document Format}            % label = sigla
\acro{ufc}[UFC]{Universidade Federal do Ceará}  % explicit short form
\symb{vel}{$v$}{Velocidade}                     % list keeps definition order
```

In text: `\ac{ROI}` (first use expands), `\acp{ROI}` (plural), `\acs{RMSD}` (short only), `\gls{vel}`.
Never type a sigla as plain text once it is defined.

## Figures

Use the class float, not `figure`. Width argument confines caption and `\fonte` to the figure.

```latex
\begin{ufcfigure}[htbp]{0.8\textwidth}
  \caption{Legenda em português.}
  \label{fig:nome}
  \includegraphics[width=\linewidth]{nome}   % .pdf/.eps preferred, from contents/figs/
  \fonte{\ownership}                         % or \fonte{Adaptado de~\cite{key}.}
\end{ufcfigure}
```

- Caption goes **above**, `\fonte` **below** (ABNT). Every float has a `\fonte`.
- Subfigures (`subcaption` is loaded by the class): `subfigure` blocks of `0.48\linewidth` joined
  by `\hfill`, each with its own `\caption` + `\label`, one shared `\fonte` at the end.
- Charts go in `ufcgrafico` (own list, "Gráfico N –"), not `ufcfigure`.
- Figure not produced yet: `\includegraphics[width=\linewidth]{example-image-duck}` (package
  `duckuments`). No extra check or conditional around the placeholder.

## Tables

```latex
\begin{ufctable}[htbp]{\textwidth}
  \caption{Legenda.}
  \label{tab:nome}
  \footnotesize
  \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llp{0.55\linewidth}}
    \toprule
    Coluna & Coluna & Texto longo \\
    \midrule
    ... \\
    \bottomrule
  \end{tabular*}
  \fonte{\ownership}
\end{ufctable}
```

Overflowing table, in this order: `\footnotesize` → `tabular*{\linewidth}` with `\extracolsep{\fill}`
→ a `p{}` column for free text → split or transpose. Never `\resizebox` (shrinks the font below
the norm unevenly). Tables spanning pages: `longtable`. booktabs rules only, no vertical lines.
When fixing one overflow, check every other table in the document for the same problem.

## Build

`latexmkrc` (copy from the template): LuaLaTeX (`$pdf_mode = 4`), biber (`$bibtex_use = 2`),
`makeglossaries` custom deps for `acn`/`glo`/`slo`. Build with `latexmk main.tex`; pinned TeX:
`mise exec -- latexmk main.tex`. Clean: `latexmk -C`.

The user runs the build. Print the command; do not run it unless asked.
