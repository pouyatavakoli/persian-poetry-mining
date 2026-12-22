# Project roadmap

## Research question

> Can thematic clusters and lexical structures explain the errors made by the poet classifier?

To answer it, the project needs four things: a classifier whose errors are worth explaining, themes found without knowledge of those errors, networks of related words, and a statistical test that connects them.

**In scope:** predicting which poet wrote a poem, K-Means and LDA, word co-occurrence networks, and the link between them.
**Out of scope:** transformer models, generating poetry, judging literary quality, a web application.

**To confirm with the professor before task P2-19:** "poet classification based on writing style" is read here as predicting *which poet* wrote a poem. It could also mean grouping poets into historical style schools (sabk).

## Phases

Each phase ends with a report and a tagged release, so the project can be submitted after any of them.

| Phase | Result | What you could submit at this point | Tag |
|---|---|---|---|
| 1. Data audit | **Complete** | Accurate, reproducible description of the dataset | `v1.1` |
| 2. Exploration and study corpus | Statistics of the corpus, frozen data split | Full exploratory analysis | `v2.0` |
| 3. Baseline classification | First classifier, checked for shortcuts | Complete classification project | `v3.0` |
| 4. Style models | Which features identify a poet | Controlled comparison of models | `v4.0` |
| 5. Topics and clusters | Named themes for every poem | Thematic study | `v5.0` |
| 6. Word networks | Word associations by poet | All three analyses in the project description | `v6.0` |
| 7. Error analysis | Tested answer to the research question | Research result | `v7.0` |
| 8. Final report | Report and slides | Finished project | `v8.0` |

```mermaid
flowchart LR
    P1[1. Data audit] --> P2[2. Exploration and corpus]
    P2 --> P3[3. Baseline] --> P4[4. Style models] --> P7[7. Error analysis]
    P2 --> P5[5. Topics] --> P7
    P5 -. content words .-> P6[6. Networks] --> P7
    P7 --> P8[8. Final report]
```

After Phase 2, one person can work on Phases 3 and 4, another on Phase 5, and a third on Phase 6 once task P5-01 is done.

## Tasks

Tasks are GitHub issues, grouped in one milestone per phase. Each is written for one person and should take one to two hours. An issue is ready to start when everything on its "Depends on" line is closed. [CONTRIBUTING.md](../../CONTRIBUTING.md) explains the setup and the working rules.

## Facts from Phase 1 that shape the plan

| Fact | Consequence |
|---|---|
| 21.8% of words are prose | Only records with `text_kind = verse` are used for modelling |
| 1,772 poems have a non-Persian language tag | They are excluded |
| Ghazals, quatrains and long poems differ in length and metre | Modelling uses ghazals only, so the classifier cannot win by recognising the form |
| Some poets have thousands of ghazals, others a handful | Poets need at least 300, and at most 500 per poet are used |
| Most poets come from a single digitisation source, and typing habits differ between sources | The classifier might recognise the typist. Text is normalised strongly and this is tested directly (P3-05 to P3-07) |
| Many poets sign the end of a poem. Hafez's name is near the end of 78% of his poems | Pen names are removed, and the effect is measured |
| About 12,000 couplets also appear in another poem | Poems that share couplets stay on the same side of the split |
| 98.0% of poems have a summary marked as AI generated | Summaries are never used |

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

The result is split once: 20% test, and 5 cross-validation folds on the other 80% (the development set).

## Design rules

1. **The test set is kept for the end.** The final classifiers are scored on it once, in P4-11. P7-07 uses it once more, to confirm the error analysis.
2. **Style and theme use different words.** The style model uses function words, metre, rhyme and structure. Topics and networks use content words. If both used the same words, themes would seem to explain errors simply because the inputs overlap.
3. **Topics, clusters and networks are fitted on the development set only,** and never see the classifier's predictions.
4. **The main score is macro-F1,** the average of the F1 scores of all poets, so every poet counts equally. It is always shown beside a simple baseline.
5. **Negative results are reported.** "Themes do not explain the errors" is a valid answer.

## Risks

| Risk | Response |
|---|---|
| The classifier learns the source instead of the poet | Tested in P3-05 to P3-07. Poet and source cannot be fully separated, so this stays a stated limitation |
| Themes explain nothing | The analysis is designed so that this is also informative |
| Laptops with about 7 GB of memory | Sparse matrices, limited vocabularies, 27,502 poems |
| An early deadline | Submit the last finished phase |
