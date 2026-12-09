# Paper Structure

The venue's call and template take precedence. Below are defaults for both paper families covered by this skill, grounded in the provenance table and verified sources. Maintain an academic register (not a technical report), and open any section that has subsections with a short introductory paragraph before the first subsection.

## Title, abstract, and keywords (both)

Before writing, collect the single main finding with its key number and `n`, and the venue's or institution's limits (abstract words, structured or not, title length, keyword count). Look the limits up in the current call or norm; never assume them.

**Abstract.** Write it last, in five moves, structured or not:

| Move | Length | Content |
| --- | --- | --- |
| Context | 1 sentence | The problem, in terms this venue's readers care about |
| Gap | 1 sentence | What is unknown or wrong, named concretely |
| Approach | 1-2 sentences | Design, data, and method, with scale (`n`, datasets, repositories) |
| Results | 2-3 sentences | Main findings with numbers and uncertainty, most important first |
| Implication | 1 sentence | What changes, bounded by the evidence |

- Numbers beat adjectives ("reduced error by 23%", not "substantially reduced error").
- No citations, claims absent from the body, or abbreviations used only once.
- Match every abstract number to the exact concept and subset in the body.
- Over the limit, cut context before results.

**Title.** Draft 5-10 candidates, then pick one that names what was studied without unsupported novelty, causality, or scope claims; contains the 2-3 terms readers search for; and fits the length limit. Prefer descriptive titles (topic and method) in CS and SE; use a declarative title (states the finding) only when the evidence is strong. Search for near-identical existing titles before settling.

**Keywords.** Choose free keywords not already in the title: synonyms, the broader field, method names. Classification is a separate field: ACM templates take CCS concepts in their own `CCSXML`/`\ccsdesc` block, not in the keywords; for IEEE, follow the publication's instructions on index terms. Ask the authors which applies when the template does not say.

**Final check.** Count the words with a tool, never by eye. Title, abstract, contribution list, and conclusion must tell the same story with the same numbers.

## Empirical software engineering and MSR papers

1. **Introduction.** Context → specific gap in named prior work → RQs (or GQM goal) and contributions. Never claim "no prior work exists" without a search.
2. **Background and related work.** Organize by theme, stating what each group covers and leaves open. Keep self-citations third-person under double-blind review.
3. **Study design.**
   - RQs paired with the exact metrics answering them.
   - Corpus source and snapshot date (repos, issues, workflows, commits).
   - Inclusion/exclusion criteria with remaining counts after each filter.
   - Annotation protocol: annotators, guidelines, conflict resolution, and agreement statistic (e.g., Cohen's kappa) with sample size.
   - Tools, model versions, LLM prompts (if used), and random seeds.
4. **Results (by RQ).** Descriptive findings before interpretation; paired comparisons for paired designs; effect sizes alongside tests (e.g., Cliff's delta with Wilcoxon); CIs at the right unit of inference.
5. **Discussion and implications.** Answer each RQ at the certainty supported by evidence; split researcher vs. practitioner implications only when both genuinely exist.
6. **Threats to validity.** One paragraph each for construct, internal, external, and conclusion validity, naming the exact design choice, likely impact, and mitigation (taken or missing). Cut boilerplate threats that fit any paper.
7. **Conclusion and data availability.** Core findings, open questions, and replication package location.

## ML, remote-sensing papers, and dissertations

1. **Problem regime first.** Measure the data regime before modeling (missingness, frequency, spatial distribution) and derive the method from those measurements.
2. **Method.** Justify every component from measured data properties. Hold loss, training budget, and data constant across compared models unless those are the experimental variable.
3. **Experimental setup.**
   - Tune on validation only; touch test once.
   - Prevent spatial and temporal overlap between train and test splits.
   - Pair SOTA baselines with non-learned or domain baselines.
   - Run cumulative ablations from base to full model.
   - Report seeds and run-to-run variance.
4. **Results and discussion.**
   - Paired differences with 95% bootstrap CIs over the independent unit (scene, region, site), never correlated pixels or windows.
   - Stratify results by regime.
   - Report compute cost and latency when relevant to the claim.
   - Document failure and abstention regimes.
5. **Presentation (ICML, CVPR, NeurIPS style).** Adapted from I-JEPA (Assran et al., CVPR 2023, arXiv:2301.08243), LeCun et al. (2006) on energy-based learning, and Lipton & Steinhardt's "Troubling Trends in Machine Learning Scholarship" (arXiv:1807.03341):
   - **Lead with the core idea in one sentence.** (I-JEPA: "The idea behind I-JEPA is simple: from a single context block, predict the representations of various target blocks in the same image.") Follow with key design choices and one headline number with setup.
   - **Page-1 teaser figure.** Place beside the abstract, plotting the headline result against main baselines on the paper's central axis (I-JEPA: linear-probe top-1 vs. pretraining GPU hours). Write a takeaway caption, not just a plot label.
   - **Map the field, then the gap.** Group prior families by trade-offs, then state what this work changes.
   - **Unify prior work and yours in one framework.** Show the difference as one changed block in a side-by-side diagram (as I-JEPA Fig. 2 unifies joint-embedding, generative, and predictive methods under energy-based models).
   - **Evidence-linked contribution bullets.** Pair each claim with its number and section ("over 2.5× faster than a ViT-S/16 pretrained with iBOT (Section 7)").
   - **Functional math only.** Keep equations that clarify a step or get referenced later; cut decorative math and never dress informal arguments as theorems.
   - **Honest terminology.** Never name components after unproven abilities ("understanding", "reasoning", "semantic attention"), redefine established terms, or use broad labels without qualifiers ("generalization across sensors", not "generalization").
6. **Dissertation chapters.** Follow the same arc across introduction, background, related work, method, experiments, and conclusion. Format PT-BR ABNT dissertations per [abnt_ufc.md](abnt_ufc.md).

## Replication package (both)

Before submission, verify the package includes:
- code with a pinned environment;
- data (or a fetch script) with explicit version;
- output-to-table/figure mapping;
- checksums or a tagged release.

Host anonymously under blind review (4open.science or anonymized Zenodo). Strip credentials, personal data, and licensed source material.

## Cross-section check

Reconcile RQs with results, method with experiments, and abstract/body/tables/figures against each other. Treat any mismatch as a substantive finding, not a wording tweak.
