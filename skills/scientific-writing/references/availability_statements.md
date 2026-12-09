# Availability and Transparency Statements

Treat each statement as a verifiable claim that must be true at submission time.

## Workflow

1. List every statement and checklist the venue's current call requires (ML venues: paper checklist; ACL/ARR: Responsible NLP checklist and Limitations; SE venues: data availability and open-science policy).
2. Confirm with the authors what they may share and how. Deposit what is shareable and obtain persistent identifiers before writing; describe restricted data by its access route.
3. Write each statement with concrete locations, licenses, and access conditions.
4. Open every link and accession logged out (private window). Never claim availability that does not exist yet.
5. Answer checklists honestly; justify every "No".

## Data availability

State where, how, and under what conditions, with persistent identifiers. Example shape: "The processed dataset is available at Zenodo (DOI [XXX]) under CC BY 4.0. Raw repository data cannot be redistributed under the platform's terms; the collection scripts and repository list are included instead."

- Prefer archives with DOIs (Zenodo, Figshare, OSF) over GitHub alone.
- "Available upon reasonable request" alone is not enough: state the restriction and the access route.
- Reserve the DOI before submission; use an anonymized archive under double-blind review.

## Replication package

- Tagged release matching the paper version, archived with a DOI.
- `README` with installation and the exact commands that regenerate each table and figure (the provenance table's script and output columns).
- Pinned environment: lockfile (`uv.lock`, `requirements.txt` with versions) or container image digest.
- Seeds, number of runs, and hardware, with variance reported (mean ± std over N seeds).
- Download and preprocessing scripts; never ship data you may not redistribute.
- Checkpoints with checksums when central to the claims.
- `LICENSE` for code and data, respecting third-party licenses, and `CITATION.cff`.

## Compute (ML and simulation)

Report hardware (GPU or CPU type and count), total compute in GPU-hours for the main experiments and for the whole project including hyperparameter search, and versions of key frameworks.

## Other statements

Take every value from the authors; never draft them from plausible defaults.
- Funding: funder names and grant numbers exactly as the funder requires.
- Competing interests: declared interests, or "none" only when the authors state it.
- Ethics: committee name and approval number, consent procedure.
- Limitations and broader impact: concrete failure modes, settings where results may not hold, potential misuse.

## Rules

- Write "fully reproducible" only when someone other than the authors reran the package from its `README`.
- AI-use disclosures and CRediT roles follow the SKILL.md rules (ask the authors first).
