---
name: engineering-docs
description: Gather a project's engineering decisions into a TeX draft, with ADRs, an architecture overview, and C4 or UML figures, for the user to carry into the team's .docx documents. Use when the user asks to write or update ADRs, an architecture or design document, or architecture diagrams (C4, UML) for readers outside the repo.
argument-hint: "[document, ADR ids, or the .docx to update]"
---

# Engineering Docs

Teams often keep ADRs and architecture documents in `.docx` files that other teams read. This skill writes a first version of those documents in TeX, from the repo's decisions and code, plus figures exported for Word. The user then carries the text into the `.docx` by hand. Each section therefore has to map one to one onto a section of the `.docx`.

## 1. Gather the sources

Each kind of claim has its own authority:

| Claim | Authority |
| --- | --- |
| What the system does today | The code, and the config and lockfiles for versions, ports, and limits |
| How and where it runs | Deployment config, infrastructure code, or the user |
| A decision's status, date, and rationale | The published ADR, in the team's `.docx` or wherever `docs/specs/project/decisions.md` says it lives |
| Structure, language, and terms | The `.docx` being updated |

- Also read the rest of `docs/specs/project/` (`architecture.md`, `glossary.md`, `database.md`, `ui.md`), the `adr-draft-*.md` files in story folders, the existing docs, and the README. They summarize the sources above and never override them.
- Read every entry in `decisions.md`, whatever its status. An entry with `Checked: —` was never compared with its source: mark it unverified in the report.
- Read each `.docx` with the `docx` skill when the agent has it, since it resolves heading styles. Otherwise list each paragraph's style and text with the stdlib, and report any heading level or tracked change you couldn't resolve:

  ```sh
  python3 -I -c "import sys,zipfile,xml.etree.ElementTree as E;W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}';r=E.fromstring(zipfile.ZipFile(sys.argv[1]).read('word/document.xml'));[print((p.find(f'.//{W}pStyle').get(f'{W}val') if p.find(f'.//{W}pStyle') is not None else '-'),'|',''.join(t.text or '' for t in p.iter(f'{W}t'))) for p in r.iter(f'{W}p')]" <file>.docx
  ```

- The draft follows the `.docx`: the same section order, heading levels, language, and names for things.

Every statement in the draft comes from one of these sources or from the user. Anything else becomes a placeholder: `\placeholder{}` for a value, which prints a red `[XXX]`, or `Lorem ipsum.` for missing text. Keep the braces empty, because text inside them prints in the PDF. The reply lists what each one is waiting for. When a source can't be read, say so in the reply, not in the document, and use a placeholder. Never invent a date, an owner, a number, or a reason for a decision.

## 2. Write the TeX

```text
docs/engineering/          or the path the user gives
  main.tex                 the document; compiles on its own
  architecture.tex         one file per document part
  adr/<id>.tex             one file per ADR, named by its id
  latexmkrc                the build; a bare `latexmk` runs it, here and on Overleaf
  figures/
    c4-<name>.tex          one standalone file per C4 view
    uml-<name>.tex         one standalone file per UML diagram
    c4.tex                 shared styles, never built on its own
    latexmkrc              a bare `latexmk` here builds every figure
```

Start from the assets:

- Copy [assets/](assets/) into the document folder: it already has this layout.
- Copy [figures/c4-context.tex](assets/figures/c4-context.tex) once per figure, renamed with the `c4-` or `uml-` prefix the figures' `latexmkrc` looks for.
- The assets hold a sample project, PodLite. Before the first build, replace every sample title, ADR field, sentence, path, node, and edge with verified content or a placeholder. Delete the sample sections the request doesn't cover.
- Write every visible string in the language of the `.docx`, or of the project's docs for a new document: headings, table headers, captions, ADR field names, and the C4 types in brackets, as in `[Pessoa]` for `[Person]`. Set `babel` to match.
- Keep the `.docx` heading order. Mark a requested section with no counterpart in the `.docx` as new.

The text has to survive being retyped into Word:

- Use only sections, plain paragraphs, `itemize` and `enumerate` lists, `booktabs` tables, figures, and `\placeholder`. No custom macros in the body, no math beyond inline symbols, and no `\ref` the reader would have to resolve.
- Each ADR follows the team's template when the `.docx` has one. Otherwise it has Context, Decision, Alternatives, and Consequences, after a table of status, date, supersedes, and affected code.
- Never include `docs/specs/` paths.
- Include story and issue numbers only when the user asks for them and confirms they may be shared.
- Include the tag sites, the code places tagged with an ADR id, only when the reader needs them or the user asks.
- Readers outside the repo always get the team's ADR ids and, under affected code, repository paths.
- Apply the `humanizer` skill to the prose before showing it.

ADR status follows `agilespec`:

- An ADR keeps the team's id and the status the team recorded.
- An `ADR-DRAFT-*` is shown as Proposed, even when the code already implements it.
- The decision a draft would replace is still shown as accepted, until the team accepts the replacement.
- Deprecated and superseded ADRs appear only where their history matters to the reader.
- Never rewrite an accepted ADR to match code that drifted from it. Keep the decision as the team recorded it, and report every place where the code doesn't follow it.

## 3. Draw the figures

Draw only the views the request or the target section needs. Each view answers one question at one level of detail. Split it when its labels can't be read at the width it will have in Word, about 16 cm.

**C4**, for structure:

| Level | Scope |
| --- | --- |
| Context | One system, its users, and the external systems it talks to |
| Container | The apps, databases, and queues inside one system |
| Component | The parts inside one container |

- The caption names the level and the scope, as in "Container view of PodLite".
- Every box shows a name, its type in brackets, and one line of responsibility, using `\cfour{name}{type}{responsibility}` from `c4.tex`. Containers and components also name their technology in the type, as in `[Container: Python, Streamlit]`.
- A container view draws the system's `boundary` around its containers, with the people and external systems they talk to outside it.
- Every arrow points one way and has a label that says what flows and, between processes, the protocol. Use two arrows for a two-way exchange.
- Add a legend when color or line style means more than the type in brackets says.
- An element that doesn't exist in the code yet uses the `planned` style, as do its arrows, and its type says so, as in `[Container, planned]`. Draw one only when an ADR or the user proposes it.
- Place nodes relative to each other with `positioning`, and never shrink a picture with `scale=`, which shrinks its text too. Put the title in the caption, never inside the picture.

**UML** is a sketch for one point, never a full blueprint:

- **Package diagram** (`pkg` and `dep` styles): module dependencies as dashed arrows from the client to the supplier, matching the dependency rules in `architecture.md`. A forbidden edge that exists in the code uses `violation`, labeled with the rule it breaks.
- **Class diagram** (`pgf-umlcd`): a domain model, with only the associations that matter and their multiplicity.
- **Sequence diagram** (`pgf-umlsd`): one flow, such as a request crossing containers. Tell synchronous calls apart from asynchronous messages. Show the replies that matter, and the alternatives or loops that change the outcome.

Draw every element and edge from the code, `architecture.md`, or an ADR. When the code and the docs disagree, draw the code and report the difference.

## 4. Build and check

The two `latexmkrc` files hold the build, so run a bare `latexmk` in each folder. Build the figures first, because `main.tex` includes their PDFs:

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

Run it from the document folder. The subshell stops at the first failing step, and its exit code is that step's.

- The root `latexmkrc` is the user's usual command, `latexmk -pdf -bibtex -interaction=nonstopmode -halt-on-error -file-line-error -synctex=1 main.tex`, written as settings. Keep it that way, and add rules there rather than on the command line.
- Everything builds with `pdflatex`, the Overleaf default. Overleaf reads the root `latexmkrc` but builds only `main.tex`, so commit the figure PDFs.
- After a failed run, `latexmk` can skip a rebuild it thinks is current. Run `latexmk -g` to force one.
- `latexmk -c` removes the build files and keeps the PDFs.

Include each figure as `\includegraphics[max width=\linewidth]{<name>.pdf}`, which never enlarges a small figure. A figure that isn't drawn yet gets a placeholder instead of the include. The PDF goes into the TeX document, and the PNG or SVG into the `.docx`.

Before saying the draft is ready:

1. Every build exits with 0, and no log has an error, an undefined reference, or a `Missing character` line.
2. Open each figure's PNG with your image-reading tool and look at it at its Word width. Without one, report the figures as not checked. Fix overlapping boxes, labels that cover arrows, labels too small to read, and hyphenated names.
3. Find every gap from the document folder with `grep -rnE --include='*.tex' -e '\\placeholder|Lorem ipsum|XPTO' . | grep -v newcommand`. A `\placeholder` call with text inside its braces is a leak to fix.

## 5. Report

| `.docx` section | TeX file | What to carry over |
| --- | --- | --- |

- The first column gives the full heading path, as in `3 Decisions > 3.2 ADR-0007`.
- The last column says `new`, `replace`, `update` with the exact paragraph or table row that changed, or `unchanged`. Never repeat unchanged text.
- List the figures with the paths of their PNG and SVG, and the `.docx` section each goes into.
- List every placeholder under the `.docx` heading it belongs to.
- List every conflict between sources, with the evidence on each side.

Carrying the text into the `.docx` only prepares the ADR. Once the team decides on it, the user runs the `agilespec` publish mode with the draft id, the final id, the link to the document, and the status. Leave `Source`, `Status`, `Checked`, supersession, and the code tags to that mode, and never copy the full ADR text into the repo's spec files.
