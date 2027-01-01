# P2-09 — Use of metres in the candidate ghazals

Short findings for the phase report (issue #9). Every number below comes from files in
`reports/phase-2-exploration/tables/`: `metre_association.csv`, `metres.csv`, `metre_counts.csv`,
`metre_by_poet.csv`, `poet_metre_summary.csv`, `filter_counts.csv` and `poets.csv`.

## Bottom line

- **Poet and metre are only weakly related overall.** Cramér's V between poet and metre is
  **0.1401** (`cramers_v` in `metre_association.csv`) on the 0–1 scale (0 = no relation, 1 = complete).
  When only ghazals with a named metre are counted, it drops to **0.1088**
  (`cramers_v_known_metres`). So metre preference is not strong enough to identify poets on its own.
- **Individual poets still differ clearly in their metre habits.** Overall, 0.14 averages across 61
  poets and 98 metre labels that mostly share the same handful of popular metres. When comparing
  two specific poets, the differences are large: for example, **Moulavi (`moulavi`, مولانا)** spreads
  his ghazals thinly across many metres (his favourite named metre is only **9.11%** of his ghazals),
  while **Saeb (`saeb`, صائب)** concentrates on a few (his favourite named metre is **30.60%**).
  Similarly, **Attar (`attar`, عطار)** favours metres that **Seyday-e Nasafi (`nasafi`, سیدای نسفی)**
  never uses at all.
- **Missing metres are concentrated in just two poets, not spread evenly.** 1,106 of 53,372 candidate
  ghazals (**2.07%**, `unknown_metre_ghazals` and `unknown_metre_percent` in `metre_association.csv`)
  have no metre. All 1,106 belong to `taleb` (طالب آملی, 962 of 1,785 = **53.89%** unknown) and `waqif`
  (واقف لاهوری, 144 of 1,200 = **12.00%** unknown); the other 59 poets have **0** (`poet_metre_summary.csv`).
  Because missingness is really a property of those two poets' records, counting `unknown` as a metre
  label inflates Cramér's V from 0.11 to 0.14.

## What is counted and how metres are labelled

- The corpus is `data/processed/candidates.parquet` (also summarised in `filter_counts.csv`):
  **53,372** candidate ghazals by **61** poets (`ghazals` and `poets` in `metre_association.csv`),
  after keeping Ghazal sections in verse, Persian-only, non-duplicate poems of at least 4 couplets,
  and poets with at least 300 remaining poems (steps in `filter_counts.csv`).
- Metre names come from joining `metre_id` to `Id` in `data/raw/ganjoor-data/metres.json` (`Rhythm`).
  Leading/trailing whitespace in `Rhythm` is stripped. A ghazal whose `metre_id` is missing never
  matches a metre row in `metres.json`, so it becomes `unknown`; row count and order never change
  (no ghazals dropped).
- After this join, all non-null `metre_id`s match `metres.json`. There are **97** distinct named metre
  strings (`named_metre_categories` in `metre_association.csv`), or **98** labels including `unknown`
  (`metre_categories`), and all are listed with counts in `metre_counts.csv`.
- Full `Rhythm` strings give the aruz foot pattern followed by the Persian metre name in parentheses,
  e.g. `فاعلاتن فاعلاتن فاعلاتن فاعلن (رمل مثمن محذوف)`. `metres.csv` gives the full string (`metre`)
  and the parenthesised name (`short_name`).
- **`unknown` is kept in the data, excluded only from "top N named metres" rankings.** `unknown` is
  missing metadata, not a metre, and mixing it into the ranking would hide a real metre below it:
  with 1,106 ghazals it would rank **12th** by raw count in `metre_counts.csv`. Every denominator
  below still uses all of each poet's ghazals (including `unknown`), and `cramers_v` includes `unknown`
  as a category so no ghazal is dropped.

## The 15 most common named metres (`metres.png`, `metres.csv`)

`figures/metres.png` plots the 15 most common **named** metres as counts of candidate ghazals. Together
they account for **48,646** ghazals (sum of `poems` for all 15 rows in `metres.csv`): **91.15%** of all
53,372 ghazals and **93.07%** of the **52,266** ghazals with a known metre
(`known_metre_ghazals` in `metre_association.csv`).

The top **12** (used as columns in `metre_by_poet.png`) sum to **46,696** ghazals (first 12 rows of
`metres.csv`), or **87.49%** of all candidate ghazals and **89.34%** of known-metre ghazals. Codes
`M01`–`M12` are shared by both figures and all metre tables:

| Code | Short name (`short_name`) | `metre_id` | Ghazals (`poems`) | % of all (`percent`) | % of known (`percent_known`) |
|---|---|---:|---:|---:|---:|
| M01 | رمل مثمن محذوف | 8 | 8,879 | 16.64% | 16.99% |
| M02 | مضارع مثمن اخرب مکفوف محذوف | 1 | 6,656 | 12.47% | 12.73% |
| M03 | رمل مثمن مخبون محذوف | 7 | 6,338 | 11.88% | 12.13% |
| M04 | مجتث مثمن مخبون محذوف | 3 | 6,291 | 11.79% | 12.04% |
| M05 | هزج مثمن سالم | 2 | 4,922 | 9.22% | 9.42% |
| M06 | هزج مثمن اخرب مکفوف محذوف | 10 | 3,569 | 6.69% | 6.83% |
| M07 | هزج مسدس محذوف یا وزن دوبیتی | 12 | 2,364 | 4.43% | 4.52% |
| M08 | خفیف مسدس مخبون | 9 | 2,218 | 4.16% | 4.24% |
| M09 | رمل مسدس محذوف یا وزن مثنوی | 6 | 1,912 | 3.58% | 3.66% |
| M10 | هزج مسدس اخرب مقبوض محذوف | 13 | 1,439 | 2.70% | 2.75% |
| M11 | مضارع مثمن اخرب | 4 | 1,244 | 2.33% | 2.38% |
| M12 | رجز مثمن سالم | 16 | 864 | 1.62% | 1.65% |

M13–M15 in `metres.csv` are `هزج مثمن اخرب` (736 poems, 1.38% of all), `منسرح مطوی مکشوف` (623, 1.17%)
and `رجز مثمن مطوی مخبون` (591, 1.11%).

## How to read the heatmap (`metre_by_poet.png`)

- Rows are the **61** poets. Columns are the **12** most common named metres above (`M01`–`M12`).
- **Each cell = (that poet's ghazals in that metre) / (all of that poet's candidate ghazals)**, shown
  as a percentage. The denominator includes the poet's `unknown` ghazals and their ghazals in metres
  outside the 12 columns, so a row's 12 cells sum to at most 100% — specifically to
  `top_metres_share_all` in `poet_metre_summary.csv` (the exact unrounded values and counts are in
  `metre_by_poet.csv` as `share` and `poems` / `poet_poems`).
- Rows are ordered from top to bottom by ascending lunar Hijri `death_year` from `poets.csv`
  (`سنایی` at **535** at the top down to `صغیر اصفهانی` at **1390** at the bottom). Ties in death year
  are broken alphabetically by `poet_slug`. Every poet's own most frequent named metre falls inside
  the 12 columns (61 of 61 poets in `poet_metre_summary.csv`).
- The colour bar runs from 0% up to **45%** (maximum single cell share — 40.89% — rounded up to a multiple of 5).

## How strongly poet and metre are related

All values below are rows of `metre_association.csv`:

| Measure | Value | What it tells us |
|---|---:|---|
| `cramers_v` | 0.140073 | Primary Cramér's V, all 53,372 ghazals, 61 poets × 98 metre labels (including `unknown`). Weak association. |
| `cramers_v_bias_corrected` | 0.133503 | Bergsma bias-corrected version of the same V; barely lower, so the 0.14 is not a small-sample artefact. |
| `cramers_v_known_metres` | 0.108795 | Cramér's V on the 52,266 ghazals with a named metre (61 poets × 97 named metres). Weak, and weaker than 0.14 once `unknown` is excluded. |
| `cramers_v_known_metres_bias_corrected` | 0.100056 | Bias-corrected version of the known-metre V (≈ 0.10). |
| `chi_square`, `chi_square_dof` | 62830.91, 5820 | Pearson chi-square (without continuity correction) and degrees of freedom `(61−1)×(98−1) = 5820` for the primary table. |
| `unknown_metre_ghazals` | 1,106 | Count of ghazals without a named metre (`unknown`). |
| `unknown_metre_share` / `unknown_metre_percent` | 0.020722 / 2.072248 | Same missingness as a fraction (0–1) and as a percentage (0–100). |
| `poets_with_unknown_metre` | 2 | Only 2 of the 61 poets (`taleb`, `waqif`) have any `unknown` metres. |
| `metre_to_poet_accuracy` vs `majority_poet_baseline` | 0.195814 vs 0.130480 | Predicting the most frequent poet of each metre gets 19.58% right vs 13.05% for always guessing the largest poet (`saeb`, 6,964 ghazals in `poet_metre_summary.csv`). |
| `metre_to_poet_accuracy_known` vs `majority_poet_baseline_known` | 0.181552 vs 0.133241 | On named metres only: 18.16% right vs 13.32% baseline. |

In plain terms: knowing a ghazal's metre improves a naive guess of its poet by roughly **6 percentage
points** (19.58% vs 13.05% overall; 18.16% vs 13.32% on known metres), and Cramér's V sits around
**0.10–0.14** on a scale where 0 is none and 1 is perfect. Metre carries real information about the poet,
but most poets draw heavily on the same few metres (M01–M04 alone are each above 11.7% of all ghazals in
`metres.csv`), so metre alone cannot separate poets well.

## Two poets (and two pairs) with clearly different metre habits

All numbers here come from `poet_metre_summary.csv` and `metre_by_poet.csv`. Both pairs below have
**0 `unknown` ghazals**, so every share equals the poet's share of both all ghazals and known-metre ghazals.

### Pair 1: `moulavi` (Rumi) vs `saeb` — broad spread vs strong concentration

- **Moulavi (`moulavi`, مولانا)** has **3,073** ghazals across **49** distinct named metres. His most
  frequent named metre is M07 `هزج مسدس محذوف یا وزن دوبیتی` at just **280 poems (9.11%)**
  (`top_metre_share_known`), which is the **lowest** `top_metre_share_known` of all 61 poets. The top 12
  named metres cover only **69.54%** of his ghazals (`top_metres_share_all`) — the lowest among the 59
  poets without unknown metres.
- **Saeb (`saeb`, صائب)** — the largest poet in the corpus with **6,964** ghazals — uses **26** named
  metres, and his favourite M01 `رمل مثمن محذوف` takes **2,131 poems (30.60%)** (`top_metre_share_known`).
  The top 12 cover **97.69%** of his ghazals.
- Concrete cell contrasts from `metre_by_poet.csv`:
  - M01 `رمل مثمن محذوف`: **254/3,073 = 8.27%** for `moulavi` vs **2,131/6,964 = 30.60%** for `saeb`.
  - M02 `مضارع مثمن اخرب مکفوف محذوف`: **126/3,073 = 4.10%** vs **1,084/6,964 = 15.57%** for `saeb`.
  - M07 `هزج مسدس محذوف یا وزن دوبیتی`: **280/3,073 = 9.11%** for `moulavi` vs just **32/6,964 = 0.46%**
    for `saeb` (about 20 times higher relative share for `moulavi`).

### Pair 2: `attar` vs `nasafi` — almost opposite metre choices

- **Nasafi (`nasafi`, سیدای نسفی)** has **560** ghazals and the **highest** `top_metre_share_known` of
  all 61 poets: **40.89%** (**229/560**) in M01 `رمل مثمن محذوف`, across only **17** named metres. The top
  12 columns cover **98.04%** of his ghazals.
- **Attar (`attar`, عطار)** has **854** ghazals across **27** named metres and a typical (near-median)
  favourite-metre share of **21.43%** (median `top_metre_share_known` across the 61 poets is **21.32%**).
  His favourite metre is **M09** `رمل مسدس محذوف یا وزن مثنوی`, which **Nasafi never uses**.
- Concrete cell contrasts from `metre_by_poet.csv`:
  - M09 `رمل مسدس محذوف یا وزن مثنوی`: **183/854 = 21.43%** for `attar` vs **0/560 = 0.00%** for `nasafi`.
  - M08 `خفیف مسدس مخبون`: **96/854 = 11.24%** for `attar` vs **0/560 = 0.00%** for `nasafi`.
  - M01 `رمل مثمن محذوف`: **37/854 = 4.33%** for `attar` vs **229/560 = 40.89%** for `nasafi`.

## Interpretation and guesses (not established by these tables)

These are hypotheses to explain the numbers, not results proven by them:

- **Different poetic styles or eras may drive metre habits.** `moulavi` (Hijri death year 672) and
  `saeb` (1080) or `nasafi` (1122) come from very different periods (`death_year` in
  `poet_metre_summary.csv`), and different literary tastes or conventions around ghazal rhythm could
  explain why Moulavi favours `هزج مسدس محذوف یا وزن دوبیتی` and Saeb favours `رمل مثمن محذوف`.
- **Some metre labels bundle related or alternative rhythms.** Ganjoor labels such as M07
  (`... یا وزن دوبیتی`, "or the metre of do-beyti") and M09 (`... یا وزن مثنوی`, "or the metre of
  masnavi") name more than one form's rhythm. Where Moulavi's habit looks "masnavi-like" or
  "quatrain-like", it may reflect how those ghazal metres overlap with rhythms familiar from other
  genres, rather than random mixing.
- **Missing metres look like a source-annotation gap, not a stylistic signature.** `taleb` and `waqif`
  are the only two poets with missing `metre_id` (both with `date_confirmed = True` in
  `poet_metre_summary.csv`). It seems plausible that particular editions or Ganjoor sources for these
  two poets simply lack metre annotations, rather than the poems lacking a rhythm.

## Caveats

- **Missingness is non-random.** Overall `unknown` is only **2.07%**, but `taleb` is **53.89%** `unknown`
  (`unknown_metre_poems` / `poems` in `poet_metre_summary.csv`). Do not read `taleb`'s low top-12 share
  (**42.41%** of all his ghazals) as unusually eclectic taste: **53.89%** of his ghazals sit in `unknown`,
  which is outside the 12 columns. Even his favourite named metre (M02) looks like 24.30% of his known
  metres but only **11.20%** of all his ghazals (`top_metre_share_all` in `poet_metre_summary.csv`).
  `waqif` likewise has **12.00%** unknown (top named metre M02: 16.10% of known vs **14.17%** of all).
- **Cramér's V depends on what counts as a category and on table shape.** Including `unknown` as a
  98th "metre" raises V from 0.1088 to 0.1401 because `unknown` separates `taleb` and `waqif` from
  everyone else. Unequal numbers of ghazals per poet (from `poets` in `poet_metre_summary.csv`, e.g.
  6,964 for `saeb` vs 560 for `nasafi`) also affect raw chi-square-based measures; bias correction
  moves V only slightly (0.1401 → 0.1335).
- **Candidate ghazals only.** Because the study corpus keeps only ghazals of at least 4 couplets from
  poets with at least 300 such poems (`filter_counts.csv`), metre habits here describe candidate
  ghazals, not each poet's masnavi, qasida, ruba'i or short ghazals.
- **Death-year ordering is approximate.** `death_year` values in `poets.csv` are lunar Hijri years,
  **23** of the 61 candidate rows in `poet_metre_summary.csv` have `date_confirmed = False` (including
  `moulavi` 672, `attar` 618 and `saeb` 1080), and exact ties in `death_year` are broken by alphabetical
  `poet_slug` rather than by birth order. Adjacent heatmap rows should not be read as a strict timeline.

## Future work

- **Check the missing metres for `taleb` and `waqif` in the source data.** Inspect their poems in
  `audit.sqlite3` (sections / whole-poem records) to see whether `metre_id` was never recorded by the
  source or was lost during section extraction, and consider whether aruz-based metre tagging or
  Ganjoor's API can fill them before training style classifiers.
- **Test metre as a model feature rather than a stand-alone identifier.** A naive metre→poet lookup
  reaches 19.58% (18.16% known-only) vs a 13.05% (13.32%) majority baseline, and V is 0.11–0.14. It is
  worth testing whether metre labels add *complementary* accuracy to word/theme features in a joint
  poet-classification model, and whether poet-metre profiles are steadier when shares use known metres
  only (`denominator="known"` is supported in `poetry_mining.metres.poet_metre_shares`).
- **Look for broad chronological patterns systematically.** Order poets into eras (using confirmed
  dates where available) and test whether metre shares shift across periods once `unknown` is handled
  explicitly.
