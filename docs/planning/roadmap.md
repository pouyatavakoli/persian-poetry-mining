# Project roadmap

## Research question

> Can thematic clusters and lexical structures explain the errors made by the poet classifier?

It is split into three questions that can be measured:

1. **How well can a poet be recognised from style alone,** and how much of the score comes from the digitisation source, the typing or the signature?
2. **Which themes and word associations does the corpus contain,** and are they stable and better than chance?
3. **Do these themes and associations predict which poems are misclassified, and which poets are confused,** beyond poem length, poet, period, metre and source?

The approach is statistical. Topics, clusters and word groups come from the data and are identified by a number and their top words. Names given by readers are for display only and never enter a test.

**In scope:** predicting which poet wrote a poem, K-Means, NMF and LDA, word co-occurrence networks, and the link between them.
**Out of scope:** transformer models, generating poetry, judging literary quality, a web application.

"Poet classification based on writing style" is read here as predicting *which poet* wrote a poem. It could also mean grouping poets into historical style schools (sabk). The first reading fits "the errors of the poet classifier" better.

## Releases

Work is ordered by release, not by method. Each release is a working version that could be submitted if the deadline came early, and each adds to the one before. A milestone on GitHub holds the issues of one release.

| Release | What it shows | Must | Should | Hours of must work |
|---|---|---:|---:|---:|
| `v1.1` | **Complete.** Reproducible audit of the dataset | | | |
| `v2.0` | Statistics of the corpus, frozen poems and split | 14 | 0 | 22 |
| `v3.0` | Poet classifier, checked for shortcuts, and one command that rebuilds everything | 10 | 1 | 15 |
| `v4.0` | Which features identify a poet, final test, written hypotheses | 11 | 2 | 16 |
| `v5.0` | Topics and clusters, and the **first answer**: do themes explain the errors? | 15 | 2 | 23 |
| `v6.0` | Word networks, and the **second answer**: do word patterns explain them? | 12 | 1 | 20 |
| `v7.0` | The answer after a placebo, other checks and the test set | 4 | 0 | 6 |
| `v8.0` | Final report, reproduced on a second computer | 8 | 1 | 12 |

Hours are the sizes written in the issues, one hour for small and 1.75 for medium. They are estimates for one person, without review.

```mermaid
flowchart LR
    V2[v2.0 Corpus] --> V3[v3.0 Baseline] --> V4[v4.0 Style models<br>and hypotheses]
    V4 --> V5[v5.0 Themes<br>first answer] --> V6[v6.0 Networks<br>second answer] --> V7[v7.0 Confirmed answer] --> V8[v8.0 Report]
    V2 -. topics can start early .-> V5
    V5 -. content words .-> V6
```

### Priorities

| Label | Meaning |
|---|---|
| `priority: must` | The submission needs it. No must issue waits for a should or could issue |
| `priority: should` | Clearly improves the result. The release can close without it |
| `priority: could` | Extra. In the milestone "Optional · Only if time is left" |

If time runs short, drop could issues first, then should issues, then the last release. Never drop the corpus checks, the hypotheses, the placebo or the reproduction.

### Working in parallel

After #19, one person can work on the classifier (#21 to #42) and another on the topics (#43 to #50). #43 also needs the radif function of #32. A third can start the networks (#56 to #62) after #43. **Nobody compares errors with themes or networks before the hypotheses (#66) are merged.** Related work (#79) and the list of tools (#98) can start at any time.

## Phases and folders

The `phase-N` labels and folders show the kind of work. Most phases match one release. The error analysis (Phase 7) is spread over v4.0 to v7.0, so that each part is tested as soon as its input exists.

| Phase | Folder in `pipelines/` and `reports/` |
|---|---|
| 1. Data audit | `phase-1-data-audit` |
| 2. Exploration and study corpus | `phase-2-exploration` |
| 3. Baseline classification | `phase-3-baseline` |
| 4. Style models | `phase-4-style-models` |
| 5. Topics and clusters | `phase-5-topics` |
| 6. Word networks | `phase-6-networks` |
| 7. Error analysis | `phase-7-error-analysis` |
| 8. Final report | `phase-8-final-report` |

## Tasks

Tasks are GitHub issues. Each is written for one person and should take one to two hours. An issue is ready to start when everything on its "Depends on" line is closed. [CONTRIBUTING.md](../../CONTRIBUTING.md) explains the setup and the working rules.

## Facts from Phase 1 that shape the plan

| Fact | Consequence |
|---|---|
| 21.8% of words are prose | Only records with `text_kind = verse` are used for modelling |
| 1,772 poems have a non-Persian language tag | They are excluded |
| Ghazals, quatrains and long poems differ in length and metre | Modelling uses ghazals only, so the classifier cannot win by recognising the form |
| Some poets have thousands of ghazals, others a handful | Poets need at least 300, and at most 500 per poet are used |
| Most poets come from a single digitisation source, and typing habits differ between sources | The classifier might recognise the typist. Text is normalised strongly and this is tested directly (#25 to #27) |
| Many poets sign the end of a poem. Hafez's name is near the end of 78% of his poems | Pen names are removed, and the effect is measured |
| About 12,000 couplets also appear in another poem | Poems that share couplets stay on the same side of the split |
| 98.0% of poems have a summary marked as AI generated | Summaries are never used |

## Planning checks

These were measured on the candidate ghazals while the plan was revised on 26/12/2026. They guided the design and are **not results**. The issues measure them again with saved code.

| Check | Outcome | Consequence |
|---|---|---|
| Refrains (radif) | 43% of ghazals repeat a content word in the radif. It is almost always the most frequent content word there, and gives 14% of content words on average | Topics would partly describe refrains. A radif word counts once per poem (#43) |
| Poem length and topics | Longer ghazals have slightly more mixed topics, correlation about 0.2 | Length is controlled with a curve, not a straight line (#70) |
| Shared couplets | 380 groups with 780 poems, the largest with 5. 84 groups span two or more poets | Grouping is safe, without long chains (#13) |
| Near copies without a shared couplet | 3 of 6,000 poems from a similarity of 0.7 | Leakage is very small. #13 confirms it |
| Links in the word network that come from few poems | About 2% | No extra rule is needed for the main network |
| Training time | About 4 seconds on function words and 11 on all words, for 17,600 poems | Nested tuning is affordable (#36) |

## The study corpus

All modelling uses one frozen set of poems. The filters give these counts on dataset commit `e052a47`:

| Step | Poems left |
|---|---:|
| One whole-poem section, form is ghazal | 64,998 |
| Verse only | 64,995 |
| No non-Persian language tag | 64,902 |
| Text not shared exactly with another record | 64,854 |
| At least 4 couplets | 62,785 |
| Poet has at least 300 such ghazals (61 poets) | 53,372 |
| At most 500 per poet, chosen at random with seed 42 | **27,502** |

The filters keep 61 of 163 poets with ghazals. #93 describes who was left out, because results only apply to the poets who stayed.

The result is split once: 20% test, and 5 cross-validation folds on the other 80% (the development set).

## Methods and how they are judged

| Part | Methods compared | Measures |
|---|---|---|
| Classifier | Majority, random, Naive Bayes, logistic regression, linear SVM, extra trees | Macro-F1, accuracy, top-3 accuracy, bootstrap intervals |
| Clusters | K-Means for eight values of k, against shuffled data | Silhouette, Davies–Bouldin, stability |
| Themes | K-Means, NMF and LDA with the same number of groups | Coherence, diversity, silhouette, Davies–Bouldin, stability, match with poet, century, source and metre |
| Networks | Three settings, against random networks | Clustering, path length, modularity, stability |
| Explaining errors of poems | Controls, then themes, then word patterns | Gain in log loss and AUC with intervals, placebo |
| Explaining confused poets | Each similarity alone, then all together | Permutation test with double semi-partialling, Holm correction |

## Design rules

1. **The test set is kept for the end.** The final classifiers are scored on it once, in #41. #72 uses it once more, to confirm the error analysis.
2. **Style and theme use different words.** The style model uses function words, metre, rhyme and structure. Topics and networks use content words. If both used the same words, themes would seem to explain errors simply because the inputs overlap.
3. **Topics, clusters and networks are fitted on the development set only,** and never see the classifier's predictions.
4. **Hypotheses come first.** #66 is merged before errors meet themes or networks, and names two main tests and the smallest effect that matters.
5. **Blind measures come before label-based ones.** A measure that compares a poem with its true poet partly restates that the poem is hard to classify. Measures that do not use the true poet are the main evidence.
6. **The main score is macro-F1,** the average of the F1 scores of all poets, so every poet counts equally. It is always shown beside a simple baseline.
7. **Negative results are reported.** "Themes do not explain the errors" is a valid answer.

## Risks

| Risk | Response |
|---|---|
| The classifier learns the source instead of the poet | Tested in #25 to #27, and again in #97. Poet and source cannot be fully separated, so this stays a stated limitation |
| Errors are random, so nothing can explain them | #94 measures how many errors several models share |
| Themes explain nothing | The analysis is designed so that this is also informative |
| A small gain looks important because there are many poems | The smallest gain that matters is fixed in #66, and gains are compared with a placebo in #97 |
| Laptops with about 7 GB of memory | Sparse matrices, limited vocabularies, 27,502 poems |
| An early deadline | Submit the last finished release |

## Changes to the plan

| Date | Change | Reason |
|---|---|---|
| 26/12/2026 | Milestones became releases, and the error analysis was spread over v4.0 to v7.0 | The research question was only answered after all other phases. Now v5.0 already gives a first answer |
| 26/12/2026 | The hypotheses (#66) moved before the topics | They waited for results that they do not need, which weakened them as predictions |
| 26/12/2026 | Added #93 to #99 | Missing: selection bias, shared errors, a fair comparison of methods, a placebo, tools used, contributions |
| 26/12/2026 | #11, #40, #53 and #63 became optional | No test depends on them. #40 is covered better by #74, which controls for other similarities |
| 26/12/2026 | #7 and #8 no longer repeat charts of the Phase 1 report | The work was already done |
