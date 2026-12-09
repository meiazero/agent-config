# Writing Principles

## Accuracy before fluency

Never trade scientific accuracy for smoother prose.

- Separate observation, estimate, interpretation, and speculation.
- Match verbs to study design ("is associated with", not "causes", for observational data).
- Never treat non-significance as equivalence or proof of zero effect.
- Pair estimates with uncertainty and keep interpretations proportionate.
- Retain conflicting evidence and plausible alternative explanations.
- State unknowns explicitly instead of papering over them.

## Confirmatory and exploratory work

- **Confirmatory:** specified before inspecting relevant data, with deviations logged.
- **Exploratory:** selected or modified after viewing the data.
- **Descriptive:** summarizes observed data without inferential claims.

Never present post hoc analyses as planned; exploratory findings remain valuable when labeled honestly.

## Complete reporting

Keep findings regardless of direction:
- negative, null, and unexpected results;
- failed or inconclusive experiments that bear on the interpretation;
- hypotheses the data weakened or disproved;
- missing data and exclusions;
- sensitivity analyses;
- deviations from the plan.

Selective omission distorts the record.

## Claims before words

Before polishing a paragraph, state its claim and evidence in one sentence. Flag every paragraph of 40+ words with no number, citation, figure or table reference, or named method, then:
- if it has a claim, rewrite the paragraph around that sentence;
- if it only restates the field, cut it or merge it into a paragraph that has a point;
- if the claim needs evidence the authors have not supplied, ask for it in chat; a pending run value may stay as `[XXX]` per the SKILL.md marker rule, but an unsupported claim or citation is verified or cut, never marked.

Definitions and transitions can legitimately pass with no evidence; judge each flag. Run `humanizer` only after this pass: polishing a paragraph that should not exist hides the problem.

## Numbers

Every reported number needs:
- a stable concept name;
- unit and scale;
- denominator when it is a share;
- n and the analysis subset;
- the time point or snapshot;
- uncertainty where one exists;
- a row in the provenance table.

Keep precision justified by the measurement. Distinguish zero from missing, not measured, and not applicable.

## Methods and results

Methods describe what was done, not what would have been ideal. Results must not use a method the methods section never introduced. Exclusions, subsets, and thresholds must agree everywhere they appear.

## Verb tense by section

Tense can vary with context, but by default:

| Section | Tense | Use it for |
| --- | --- | --- |
| Introduction | Present or past | The context, the research problem and why it matters, and the paper's objectives |
| Method | Past | The study design, participants, materials, and procedures |
| Results | Past | The data and the results obtained |
| Discussion | Present or future | What the results mean, their implications, and the study's contribution |
| Conclusion | Present | The main results and conclusions, and their relevance to the field |

Cited literature, in any section: present for established knowledge ("F1 is the standard metric for this task"), past for one study's finding ("Silva et al. reported a 12% gain").

Examples, in Portuguese as the owner gave them. Their numbers only illustrate the tense; never reuse them as data.

- **Introdução:** "O aquecimento global foi um dos assuntos mais comentados nas duas últimas décadas. Este estudo apresenta uma revisão da literatura sobre o impacto da mudança climática no ecossistema."
- **Método:** "A pesquisa foi realizada em um laboratório de microbiologia, utilizando uma amostra de 50 indivíduos. Os participantes foram submetidos a um teste de tolerância à glicose, após um período de jejum de 12 horas."
- **Resultados:** "Os resultados mostraram uma diferença significativa no nível de glicose no sangue antes e depois do teste (p < 0,05). Além disso, observou-se uma correlação positiva entre o índice de massa corporal e a resposta à glicose (r = 0,30)."
- **Discussão:** "Os resultados sugerem que a intolerância à glicose pode estar associada ao excesso de peso e ao sedentarismo. Esses achados são importantes para a prevenção e o tratamento da diabetes tipo 2, que é uma doença crônica com alta prevalência em todo o mundo. Futuros estudos podem explorar novas estratégias para reduzir o risco de desenvolver a doença."
- **Conclusão:** "Os resultados deste estudo contribuem para a compreensão dos mecanismos fisiopatológicos da doença e podem auxiliar na tomada de decisões clínicas e políticas."

In audit mode, flag a sentence whose tense breaks this pattern without a reason, such as a Results sentence in the future tense.

## Limitations

Identify specific sources of bias, error, or transportability limits and their likely direction when supported by evidence. Never pad with a generic limitations paragraph.

## Language

Write directly and precisely. Avoid arbitrary sentence-length, citation-density, recency, or figure quotas — they invite padding and weak claims. Define each abbreviation once and use one consistent term per concept.
