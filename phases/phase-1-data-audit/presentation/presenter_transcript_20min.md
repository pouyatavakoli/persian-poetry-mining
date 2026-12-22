# Ganjoor under the microscope — 20-minute presenter transcript

**Presentation:** Dataset characterization & quality assessment  
**Presenters:** Pouya Tavakoli and Fatemeh Saeedi (with Mohammadreza Behlaqa credited on the title slide)  
**Target duration:** 20 minutes  
**Suggested split:** Presenter 1 = slides 1–8; Presenter 2 = slides 9–17; both handle questions.  
**Pacing:** The timings below total approximately 20:00. Speak at a measured academic pace; do not read chart labels that are too small to be legible.

> Important scope discipline: the deck's headline totals are full-run figures. Individual chart populations and filters must be checked in `results/assets/asset_manifest.json`. Do not infer exact chart values from the shape of a chart or claim every figure represents all 140,017 poems.

---

## Slide 1 — Title (0:35) — Presenter 1

Good [morning/afternoon]. Today we are presenting Phase 1 of our data-mining project on the Ganjoor corpus. Our focus in this phase is dataset characterization and quality assessment.

Before applying data-mining methods, we first need to understand the material those methods will operate on. We need to know the scale of the corpus, how its records are organized, what metadata is available, and which data-quality issues may affect later analysis.

This presentation is therefore an audit and a baseline. We are not presenting a literary discovery or a predictive model today. We are explaining what the dataset contains and what should be considered before mining it.

## Slide 2 — Why audit before mining? (1:05) — Presenter 1

Our starting question is simple: before mining a corpus, what is actually in it, and what can we trust?

We organized the audit around three dimensions.

The first is coverage. We want to know how much data was processed and how the poem records are distributed across poets. A large corpus can still be unbalanced.

The second is structure. The data is not just a collection of text strings. It contains poems, verses, sections and annotations. We need to know whether these units are represented and connected consistently.

The third is quality. We need to distinguish records that are usable from records that are incomplete, duplicated or unusual.

These dimensions define the purpose of Phase 1: establish an evidence base and make the limitations visible before we make claims based on the corpus.

## Slide 3 — One corpus, multiple analytical units (1:05) — Presenter 1

The full-run report contains 140,017 poem records and 3,176,172 verse records, covering 247 observed poets. The reported parsing-error count is zero.

Dividing the number of verse records by the number of poem records gives approximately 22.7 verse records per poem on average.

These numbers establish the scale of the dataset, but they should not be confused with a quality guarantee. A parser can complete without reporting an error while the source still contains missing metadata, duplicate text or unusual structures.

It is also important to distinguish analytical units. Some questions are about poems, some about individual verses, and others about sections or annotations. The correct unit depends on the research question.

## Slide 4 — The audit pipeline (1:20) — Presenter 1

This slide summarizes the audit pipeline.

The process begins with the discovered candidate set. The source records are parsed and normalized, after which the information is organized into separate analytical units.

We retain poem-level records, verse-level records, section-level structure and annotation relationships. We then perform structural and metadata checks and produce machine-readable outputs and visual summaries.

The order matters. If verse ordering is wrong, for example, a later analysis of poem structure can be affected. If metadata is missing or incorrectly connected, filtering and comparisons can also become unreliable.

The purpose of the pipeline is not simply to produce charts. It is to preserve traceability between the source data, the normalized representation and the audit evidence.

## Slide 5 — What the audit produces (1:05) — Presenter 1

The audit produces several related outputs.

At the poem level, `poems.csv` contains one record per poem. `verses.csv` contains ordered verse records linked to their poems. `sections.csv` preserves section-level organization.

The annotation layer is represented through `literary_tags.csv` and `poem_tags.csv`, which separate tag definitions from the relationships between tags and poems.

For quality assessment, we produce `quality_checks.csv` and `audit_summary.json`. The run also provides a SQLite working database and a visual report.

An important design choice is that raw, normalized and model-oriented text are retained separately. This allows a later task to select an appropriate text representation without losing the distinction between the original and transformed data.

## Slide 6 — Read every chart with its scope (1:00) — Presenter 1

Before discussing the visual results, we need to make one methodological distinction.

The headline total of 140,017 poems comes from the full-run report. However, that does not automatically mean every chart uses all 140,017 records.

Each figure may have its own population, filters or generation settings. These details should be checked in `results/assets/asset_manifest.json`.

This matters because a chart can be interpreted incorrectly if its scope is assumed rather than verified. Throughout the presentation, we will distinguish full-run findings from chart-level observations.

This is a small but important point about reproducibility: a figure should be accompanied by enough information to establish exactly which records it represents.

## Slide 7 — Poet representation is not uniform (1:05) — Presenter 1

This figure examines the distribution of poem records across poets.

The key issue is imbalance. Different poets may contribute very different numbers of records. If we compare poets directly using raw totals, contributors with more records can dominate the result.

For example, a corpus-wide word or feature frequency may partly reflect which poets are most represented, rather than a pattern shared equally across poets.

That does not mean the distribution is wrong. It means we need to account for it when designing later experiments.

A reasonable next step is to report group sizes and consider minimum-support thresholds or stratified comparisons. The objective is to avoid interpreting sample-size differences as literary differences.

## Slide 8 — Poem length has two dimensions (1:00) — Presenter 1

This figure presents the distribution of poem word counts.

Word count is important because longer poems naturally contain more opportunities for words, phrases and other features to occur. A raw feature count can therefore be strongly related to poem length.

We should also pay attention to the tails of the distribution. Very short or very long records may be worth inspecting, but unusual length alone does not prove that a record is erroneous. It may reflect a genuine difference in poetic form.

For later analysis, we should inspect extreme records and either normalize length-sensitive features or compare poems within appropriate groups.

I will now hand over to the second presenter, who will continue with verse structure, metadata and the quality findings.

## Slide 9 — Preserve verse position and form (1:05) — Presenter 2

Thank you. The next figure concerns verse-position categories.

A poem is a sequence, not simply a bag of words. The position of a verse and its relationship to other verses can carry structural information.

If we flatten a poem into one long text string, we may lose ordering and section boundaries. That can be a problem for any later task that depends on form or position.

The practical recommendation is to preserve verse order and section context in downstream representations. Even if a particular model eventually uses a flattened text input, the structured source should remain available so that the transformation is explicit and reversible.

## Slide 10 — Metre is mostly present, but in two places (1:20) — Presenter 2

This slide corrects our first version, which reported 37.30 percent of poems as missing metre metadata.

That figure counted only metre recorded on the poem itself. It covers 52,232 poems. But the dataset can also record metre on the sections of a poem, and 44,037 of those poems have it there.

So 8,195 poems, or 5.85 percent, have no metre at any level. More than half of these are pure prose, where metre does not apply.

The lesson is that a missing value depends on where you look. Before calling a field incomplete, we need to know every place the source can store it.

Rhyme follows the same pattern: 34.04 percent have no rhyme letters on the poem, but only 3.12 percent have none at any level.

## Slide 11 — Verse-count distribution (0:55) — Presenter 2

Word count is only one way to measure poem length. Verse count provides a structural perspective.

The distribution can help identify very short or very long records that may deserve closer inspection. But again, an unusual count is not automatically an error.

Poetic forms differ, and a threshold that is appropriate for one form may be inappropriate for another.

Therefore, records should be interpreted in context. We should compare them within relevant forms before deciding whether they are anomalies or valid examples of different structures.

## Slide 12 — Metadata completeness (1:00) — Presenter 2

This figure shifts attention from text length to metadata availability.

Different metadata fields support different research questions. Missing poet, metre, rhyme or other descriptive information can affect which records are usable for a particular analysis.

A single overall completeness score would hide these differences. A dataset might be complete for one field and substantially incomplete for another.

For that reason, missingness should be profiled field by field before filtering the corpus. The analysis sample should be selected according to the requirements of the research question, not by applying one global completeness rule.

## Slide 13 — The quality picture (1:00) — Presenter 2

This visual summarizes the quality-check results.

The important point is that data quality is not one single score. Different checks identify different conditions, and those conditions require different responses.

Some findings may justify isolating records from text feature extraction. Others may require manual review. Missing annotations may need to be interpreted rather than corrected.

We should also remember the scope rule from earlier: the figure's population and filters should be verified in the asset manifest. The full-run totals are reported separately.

The next slide groups the main findings according to the response they require.

## Slide 14 — Three findings, three responses (1:35) — Presenter 2

We group the findings into three categories: isolate or fix, review, and interpret.

First, isolate or fix. The report identifies four poems with empty text and 889 empty verse records. These should not enter text feature extraction without investigation. At the same time, we should preserve their identifiers and provenance so that the records remain traceable.

Second, review. There are 372 duplicate normalized texts, 1,520 single-verse poems and 6,524 poems with odd verse counts. These are candidates for inspection, not automatic deletion. Duplicate normalized text may have different source contexts, and short or odd verse counts may be valid for some poetic forms.

Third, interpret. At any level, 5.85 percent of poems have no metre and 3.12 percent have no rhyme letters. Most of these are prose, so this is rarely a data defect.

The central lesson is that cleaning should be task-aware. We should not apply one rule to every anomaly.

## Slide 15 — Annotation coverage (0:55) — Presenter 2

Annotation coverage tells us how much of the plotted corpus carries the available labels.

This matters especially if later work uses supervised learning or compares groups defined by annotations. If coverage differs substantially across annotation types, the available sample may also differ from one task to another.

We should therefore report coverage separately for each annotation type. Combining all labels into one overall quality score would conceal which labels are actually available.

## Slide 16 — Section types carry structural context (0:55) — Presenter 2

Section types provide another layer of structure inside poems.

Preserving this information can matter because section boundaries and types may influence how a poem should be represented. Two poems can have similar text while having different internal organization.

For later feature engineering, we should keep section boundaries and types available rather than flattening them away during preprocessing.

This is consistent with the broader design principle of the audit: retain the structure first, then decide which parts are needed for a specific analytical task.

## Slide 17 — Structural checks: what passed? (1:05) — Presenter 2

The audit also reports several positive structural checks.

There were zero duplicate poem IDs, zero missing verse-order values, zero duplicate poem-and-order pairs, and zero reported parse errors.

These results support the integrity of the specific properties that were checked. In particular, they are useful for establishing that the exported records have consistent identifiers and verse-order fields under these checks.

However, passing these checks does not prove that every annotation is semantically correct. Structural integrity and semantic validity are different questions.

For example, a verse can have a valid position value while the interpretation of its poetic role still requires domain-specific validation.

## Slide 18 — What Phase 1 delivered and what follows (1:30) — Presenter 2

To conclude, Phase 1 delivered a full-corpus profile with 140,017 poems, more than 3.17 million verse records and 247 observed poets.

It also produced relational CSV exports, a SQLite working database, machine-readable quality summaries, visual exploration and an explicit policy for handling anomalies.

The next phase should begin with the issues identified here. We should resolve or isolate empty records, review duplicate-text candidates, and then define the mining unit and research question.

After that, we can engineer features appropriate to the task, control for missingness and sample imbalance, and validate the resulting representations before applying mining methods.

The main conclusion is that Ganjoor provides a substantial starting point, but trustworthy analysis depends on preprocessing that respects the structure and limitations of the corpus. In other words, Phase 1 does not end the analytical work; it makes the assumptions and risks of the next phase explicit.

## Slide 19 — Questions (0:25) — Both presenters

Thank you for your attention. We would be happy to answer your questions.

---

## Timing summary

| Slide | Duration | Speaker |
|---|---:|---|
| 1 | 0:35 | Presenter 1 |
| 2 | 1:05 | Presenter 1 |
| 3 | 1:05 | Presenter 1 |
| 4 | 1:20 | Presenter 1 |
| 5 | 1:05 | Presenter 1 |
| 6 | 1:00 | Presenter 1 |
| 7 | 1:05 | Presenter 1 |
| 8 | 1:00 | Presenter 1 |
| 9 | 1:05 | Presenter 2 |
| 10 | 1:20 | Presenter 2 |
| 11 | 0:55 | Presenter 2 |
| 12 | 1:00 | Presenter 2 |
| 13 | 1:00 | Presenter 2 |
| 14 | 1:35 | Presenter 2 |
| 15 | 0:55 | Presenter 2 |
| 16 | 0:55 | Presenter 2 |
| 17 | 1:05 | Presenter 2 |
| 18 | 1:30 | Presenter 2 |
| 19 | 0:25 | Both |
| **Total** | **20:00** | |

## Delivery notes

- Presenter 1 covers the motivation, scale, pipeline, outputs, scope caveat and first two distribution charts.
- Presenter 2 begins at the verse-position slide and covers the remaining findings and conclusion.
- Use the chart itself as the visual focus. Do not read every tick label; explain the analytical implication.
- If a chart appears too dense when projected, point to the broad pattern and state only values explicitly supported by the full-run report.
- Before presenting, confirm that all referenced images exist in `results/assets/` and inspect `results/assets/asset_manifest.json` for figure-level scope.
- The source report notes that index-shard reconciliation was not performed. If asked about completeness of indexing, state this limitation rather than implying reconciliation occurred.
