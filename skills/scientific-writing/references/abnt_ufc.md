# ABNT LaTeX (UFCdoc)

Load only for PT-BR ABNT documents (dissertação, tese, TCC, relatório).

Reference implementation: the `ABNT class` entry in `~/.config/agent-config/private-refs.md` (`UFCdoc` class on `memoir`). Check its `docs/COMANDOS.md` before inventing macros — most ABNT elements are built in. Live reference: the `ABNT document` entry. If the file is missing, use the rules below.

Target standards: NBR 14724:2024, 6023:2018, 6024:2012, 6027:2012, 6028:2021, 10520:2023, and UFC guide (Resolução nº 17/CEPE, 2022).

## Language

Follow the `idioma=` class option (default `portugues`) for every caption, table header, axis label, algorithm keyword, and figure text — English labels inside a PT-BR document are a bug. Use decimal commas in prose (`15,1\%`, `23.708`) and `{,}` in math (`$1{,}6$`).

## Citations — numeric system only

The class supports only `abnt-numeric` (never author-date). Do not load another `biblatex` style.

- `~\cite{key}` → `[n]`; `\cites{a}{b}` for multiple; `\cite[p.~6]{key}` for page numbers.
- Short direct quote (≤ 3 lines): inline in quotes with page number.
- Long direct quote (> 3 lines): `\begin{citacao} ... \cite[p.~6]{key}.\end{citacao}` without quotes.
- Load `.bib` files via `\addbibresource{addons/<file>.bib}` in `preamble.tex` and print with `\printbibliography` (built via `biber`).
- Every sourced number, year, or claim must map to a `.bib` entry; verify or cut — never cite from memory.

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

- `scripts/tex_lint.py <dir>` checks the float type, `\caption` above, and `\fonte` below.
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

Fix overflowing tables in order: `\footnotesize` → `tabular*{\linewidth}` with `\extracolsep{\fill}` → a `p{}` column for free text → split or transpose. Never use `\resizebox` (it shrinks fonts unevenly below the norm). Use `longtable` across pages, `booktabs` rules only, and no vertical lines. When fixing one overflow, check all other tables too.

## Build

Copy `latexmkrc` from the template: LuaLaTeX (`$pdf_mode = 4`), `biber` (`$bibtex_use = 2`), and `makeglossaries` custom deps for `acn`/`glo`/`slo`. Build via `latexmk main.tex` (or `mise exec -- latexmk main.tex`); clean via `latexmk -C`.

Print the build command for the user — do not run it unless asked.
