---
name: engineering-docs
description: Gather a project's engineering decisions into a TeX draft, with ADRs, an architecture overview, and C4 or UML figures, for the user to carry into the team's .docx documents. Use when the user asks to write or update ADRs, an architecture or design document, or architecture diagrams (C4, UML) for readers outside the repo.
argument-hint: "[document, ADR ids, or the .docx to update]"
---

# Engineering Docs

Teams often maintain ADRs and architecture docs in `.docx` files for external readers. This skill drafts those documents in TeX from the repo's code and decisions, alongside figures exported for Word, so the user can transfer them by hand. Every section must map one-to-one to a section in the target `.docx`.

## 1. Gather sources

Each claim type has a single authority:

| Claim | Authority |
| --- | --- |
| Current system behavior | Code, plus config and lockfiles for versions, ports, and limits |
| Runtime and deployment | Deployment config, infrastructure code, or the user |
| Decision status, date, and rationale | Published ADR in the team's `.docx` or wherever `docs/specs/project/decisions.md` points |
| Structure, language, and terminology | The target `.docx` |

- Also read `docs/specs/project/` (`architecture.md`, `glossary.md`, `database.md`, `ui.md`), `adr-draft-*.md` in story folders, existing docs, and the README. They summarize the authorities above and never override them.
- Read every entry in `decisions.md`, regardless of status. Mark entries with `Checked: —` as unverified in the report.
- Read `.docx` files with the `docx` skill when available (it resolves heading styles). Otherwise dump paragraph styles and text via stdlib, and note any unresolved heading levels or tracked changes:

  ```sh
  python3 -I -c "import sys,zipfile,xml.etree.ElementTree as E;W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}';r=E.fromstring(zipfile.ZipFile(sys.argv[1]).read('word/document.xml'));[print((p.find(f'.//{W}pStyle').get(f'{W}val') if p.find(f'.//{W}pStyle') is not None else '-'),'|',''.join(t.text or '' for t in p.iter(f'{W}t'))) for p in r.iter(f'{W}p')]" <file>.docx
  ```

- Match the target `.docx`: section order, heading levels, language, and naming.

Every statement must trace to these sources or the user. For anything missing, insert `\placeholder{}` (prints a red `[XXX]`) for values or `Lorem ipsum.` for missing prose — keep the braces empty, as anything inside prints in the PDF — and list what each placeholder needs in the reply. If a source is unreadable, say so in the reply (not the document) and use a placeholder. Never invent dates, owners, numbers, or decision rationales.

## 2. Write the TeX

```text
docs/engineering/          or the path the user gives
  main.tex                 standalone document entry point
  architecture.tex         one file per document part
  adr/<id>.tex             one file per ADR, named by its id
  latexmkrc                build config; bare `latexmk` runs locally and on Overleaf
  figures/
    c4-<name>.tex          standalone C4 view
    uml-<name>.tex         standalone UML diagram
    c4.tex                 shared styles (not built standalone)
    latexmkrc              bare `latexmk` builds all figures
```

Start from the assets:

- Copy [assets/](assets/) into the document folder to establish this layout.
- Copy [figures/c4-context.tex](assets/figures/c4-context.tex) per figure, prefixed with `c4-` or `uml-` so `figures/latexmkrc` picks it up.
- Assets contain a sample project (PodLite). Before the first build, replace every sample title, ADR field, sentence, path, node, and edge with verified content or a placeholder, and delete unused sample sections.
- Write all visible strings in the language of the `.docx` (or project docs for a new document): headings, table headers, captions, ADR field names, and bracketed C4 types (e.g., `[Pessoa]` for `[Person]`). Configure `babel` to match.
- Preserve `.docx` heading order; mark requested sections with no `.docx` counterpart as new.

Keep markup Word-transferable:

- Use only sections, plain paragraphs, `itemize`/`enumerate`, `booktabs` tables, figures, and `\placeholder`. Avoid body custom macros, non-inline math, and `\ref` cross-references.
- Follow the `.docx` ADR template if present; otherwise use a metadata table (status, date, supersedes, affected code) followed by Context, Decision, Alternatives, and Consequences.
- Never include `docs/specs/` paths.
- Include story/issue numbers only when requested and cleared for sharing.
- Include ADR tag sites in code only when needed or requested.
- External readers always get team ADR IDs and repository paths under affected code.
- Apply `humanizer` to the prose before showing it.

ADR status follows `agilespec`:

- Keep the team's ADR ID and recorded status.
- Show `ADR-DRAFT-*` as Proposed, even if implemented in code.
- Keep a decision slated for replacement as Accepted until the team accepts the replacement.
- Include deprecated and superseded ADRs only when their history matters.
- Never rewrite an accepted ADR to match drifted code; keep the recorded decision and report every code deviation.

## 3. Draw the figures

Draw only the views needed for the request. Each view answers one question at one level of detail; split any diagram whose labels become illegible at Word width (~16 cm).

**C4** (structure):

| Level | Scope |
| --- | --- |
| Context | One system, its users, and external systems |
| Container | Apps, databases, and queues inside one system |
| Component | Parts inside one container |

- Name the level and scope in the caption (e.g., "Container view of PodLite").
- Format every box with `\cfour{name}{type}{responsibility}` from `c4.tex`: name, bracketed type, one-line responsibility. Containers and components include technology in the type (e.g., `[Container: Python, Streamlit]`).
- Wrap containers in a `boundary` on container views, placing people and external systems outside.
- Keep arrows one-way, labeled with payload/action and (between processes) protocol. Use two arrows for two-way exchange.
- Add a legend whenever color or line style conveys information beyond the bracketed type.
- Style unbuilt elements and their arrows as `planned` with `[..., planned]` in the type; draw them only when proposed by an ADR or the user.
- Position nodes relatively with `positioning`; never use `scale=` (it shrinks text). Put titles in captions, never inside diagrams.

**UML** (focused sketches, never full blueprints):

- **Package diagram** (`pkg` and `dep` styles): dashed arrows from client to supplier matching `architecture.md` rules. Mark forbidden existing edges with `violation` and the broken rule.
- **Class diagram** (`pgf-umlcd`): domain model showing only essential associations and multiplicities.
- **Sequence diagram** (`pgf-umlsd`): one flow (such as a cross-container request), distinguishing sync calls from async messages and showing only outcome-changing replies, alternatives, and loops.

Base every element and edge on code, `architecture.md`, or an ADR. If code and docs conflict, draw the code and report the mismatch.

## 4. Build and check

Both `latexmkrc` files configure the build, so run bare `latexmk` in each folder. Build figures first so `main.tex` can include their PDFs:

```sh
(
  set -e
  cd figures
  latexmk
  for f in *.pdf; do
    [ -f "$f" ] || continue
    pdftocairo -png -r 300 -singlefile "$f" "${f%.pdf}"
    pdftocairo -svg "$f" "${f%.pdf}.svg"
  done
  cd ..
  latexmk
)
```

Run from the document folder. The subshell stops on the first error and returns its exit code.

- The root `latexmkrc` encodes `latexmk -pdf -bibtex -interaction=nonstopmode -halt-on-error -file-line-error -synctex=1 main.tex`. Add build rules there, not on the CLI.
- Everything builds with `pdflatex` (Overleaf's default). Because Overleaf only builds `main.tex`, commit the figure PDFs.
- After a failed run, use `latexmk -g` to force a rebuild if `latexmk` thinks outputs are current.
- Use `latexmk -c` to clean auxiliary files while keeping PDFs.

Include figures with `\includegraphics[max width=\linewidth]{<name>.pdf}` so small figures are never upscaled. Use a placeholder for undrawn figures. Put PDFs in TeX and PNG/SVG in `.docx`.

Before calling the draft ready:

1. Every build exits 0 with no errors, undefined references, or `Missing character` lines in logs.
2. Inspect each figure PNG visually at Word width (if no image-reading tool is available, mark figures unchecked). Fix overlapping boxes, arrow-covering labels, tiny text, and hyphenated names.
3. Scan for gaps from the document folder: `grep -rnE --include='*.tex' -e '\\placeholder|Lorem ipsum|XPTO' . | grep -v newcommand`. Fix any `\placeholder` with non-empty braces.

## 5. Report

| `.docx` section | TeX file | What to carry over |
| --- | --- | --- |

- Use full heading paths in column 1 (e.g., `3 Decisions > 3.2 ADR-0007`).
- Column 3 states `new`, `replace`, `update` (naming exact paragraphs/rows), or `unchanged`. Never repeat unchanged text.
- List figure PNG/SVG paths and their target `.docx` sections.
- List every placeholder under its `.docx` heading.
- List every source conflict with evidence from each side.

Copying text into `.docx` only prepares the ADR. Once the team decides, the user runs `agilespec` publish mode with the draft ID, final ID, document link, and status. Leave `Source`, `Status`, `Checked`, supersession, and code tags to publish mode, and never copy full ADR text into repo specs.
