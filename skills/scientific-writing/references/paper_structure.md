# Paper Structure

The venue's call and template decide the final structure. These are the defaults for the two kinds of work this skill serves. Each section builds on facts from the provenance table and verified sources.

## Title and abstract (both kinds)

- The title names what was studied without claiming novelty, causality, or scope the paper does not support.
- Write the abstract last. It mirrors the paper: problem, approach, data, main result with its number and uncertainty, and a conclusion limited to that result.
- Every number in the abstract matches the same concept and subset in the body.

## Empirical software engineering and MSR papers

1. **Introduction.** Context, then the specific gap in named prior work, then the research questions (or a GQM goal) and the contributions. No "no prior work exists" claim without a search behind it.
2. **Background and related work.** Grouped by theme. For each group, state what it covers and what it leaves open for this study. Self-citations in the third person under double-blind review.
3. **Study design.**
   - Research questions, each with the metric that answers it.
   - Data source and the snapshot date of the corpus (repositories, issues, workflows, commits).
   - Inclusion and exclusion criteria, with the count left after each filter.
   - Annotation protocol: who labeled, with what guide, how disagreements were resolved, and the agreement statistic (e.g. Cohen's kappa) on what sample.
   - Tools and model versions, prompts if an LLM is part of the method, and seeds.
4. **Results, by RQ.** Descriptive results before interpretation. Paired comparisons where the design is paired, effect sizes with the test (e.g. Cliff's delta with Wilcoxon), and intervals at the right unit of inference.
5. **Discussion and implications.** Answer each RQ at the certainty the evidence supports. Separate implications for researchers from those for practitioners only when both exist.
6. **Threats to validity.** One paragraph each for construct, internal, external, and conclusion validity. Each threat names the specific design choice, its likely effect on the result, and the mitigation taken or still missing. A generic threat that would fit any paper gets deleted.
7. **Conclusion and data availability.** What the study found, what remains open, and where the replication package lives.

## ML and remote-sensing papers, and the dissertation

1. **Problem regime first.** Measure the regime in the data before modeling (e.g. how much signal is missing, how often, where) and let that measurement motivate the method.
2. **Method.** Every component answers a measured property of the data. Hold loss, training budget, and data constant across compared models unless the comparison is about them.
3. **Experimental setup.**
   - Tune on validation only; evaluate on test once.
   - Splits avoid spatial and temporal overlap between train and test.
   - Include non-learned or domain baselines next to state-of-the-art models.
   - Run ablations cumulatively from the base model to the full one.
   - Report seeds and run-to-run variance.
4. **Results and discussion.**
   - Paired differences with 95% intervals from a bootstrap over the independent unit (scene, region, site), not over correlated pixels or windows.
   - Stratify results by regime.
   - Report cost and latency when they bear on the claim.
   - Report the regimes where the method fails or should abstain.
5. **Presentation (ICML, CVPR, NeurIPS style).** Patterns taken from I-JEPA (Assran et al., CVPR 2023, arXiv:2301.08243), LeCun et al.'s 2006 tutorial on energy-based learning, and Lipton and Steinhardt's "Troubling Trends in Machine Learning Scholarship" (arXiv:1807.03341).
   - **The idea in one sentence, early in the abstract.** I-JEPA: "The idea behind I-JEPA is simple: from a single context block, predict the representations of various target blocks in the same image." Then the design choices that make the idea work, then one headline number with its setup.
   - **A teaser figure on page 1.** It sits next to the abstract and plots the headline result against the main baselines on the axis the paper argues about (I-JEPA: linear-probe top-1 against pretraining GPU hours). The caption states the takeaway, not only what is plotted.
   - **Map the field, then the gap.** The introduction names the families of prior approaches with what each one buys and costs, then states what this work changes.
   - **One formulation for prior work and yours.** Cast prior methods and the new one in a shared framework with one side-by-side diagram, so the difference reads as one changed block (I-JEPA Fig. 2 puts joint-embedding, generative, and predictive architectures under energy-based models). The 2006 tutorial shows the same move: one definition, inference and learning in one sentence each, then many existing models as special cases.
   - **Contributions as bullets that point to evidence.** Each bullet holds a claim, its number, and the section that backs it ("over 2.5× faster than a ViT-S/16 pretrained with iBOT (Section 7)").
   - **Math that clarifies.** Every equation is used later or makes a step precise. Drop equations that only decorate, and never present an informal argument as a theorem.
   - **Terms without false promises.** Do not name a component after an ability the paper has not shown ("understanding", "reasoning", "attention to semantics"). Do not give an established term a new meaning. Say which kind of a broad word you mean ("generalization across sensors", not "generalization").
6. **Dissertation chapters.** The same logic spread over introduction, background, related work, method, experiments, and conclusion. A PT-BR dissertation under ABNT formats per [abnt_ufc.md](abnt_ufc.md).

## Replication package (both kinds)

Before submission, check that the package contains:
- code with a pinned environment;
- data, or a script that fetches it, with its version;
- a mapping from each output to the table or figure that reports it;
- checksums or a tagged release.

Under blind review, host it anonymously (e.g. 4open.science or an anonymized Zenodo record). Never put credentials, personal data, or licensed source documents in it.

## Cross-section check

Compare the RQs with the results that answer them, the method with what the results used, and the abstract, body, tables, and figures with each other. Any mismatch is a finding, not a wording fix.
