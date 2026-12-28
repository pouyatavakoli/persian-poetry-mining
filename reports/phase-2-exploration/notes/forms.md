# Poetic forms and poem lengths (P2-08)

Short findings for the Phase 2 report. All numbers come from the CSV files in `tables/` listed below (percentages in text are rounded to two decimal places; differences in percentage points and ratios are computed from the unrounded values and then rounded).

**What is counted.** Both new charts and both new tables use only verse records (`text_kind = 'verse'`). A poem's form is the `poem_format` of its single whole-poem section, and only when that label is non-blank. In the form-mix chart, a poem that has no whole-poem section, more than one whole-poem section, no section row in the database, or a blank form label is labelled `No single form` rather than dropped or given a form at random.

**Source tables and figures:**

- Phase 2 tables: `../tables/length_by_form.csv` (required columns `poem_format, poems, q1, median, q3, max`), `../tables/forms_by_poet.csv` (supporting long table `poet_slug, poem_format, poems, percent`, with unrounded percentages so each poet's rows sum to 100%), `../tables/filter_counts.csv`.
- Phase 1 tables: `../../phase-1-data-audit/tables/poem_forms.csv`, `../../phase-1-data-audit/tables/text_kinds.csv`, `../../phase-1-data-audit/tables/descriptive_statistics.csv`.
- Phase 2 figures: `../figures/length_by_form.png` (log-scale box plot of `verse_words` for the six largest forms) and `../figures/forms_by_poet.png` (100% stacked bars of form shares for the ten poets with the most verse poems).
- Phase 1 poems-per-form chart (not recreated here): `../../phase-1-data-audit/figures/report_forms.png` and its table `../../phase-1-data-audit/tables/poem_forms.csv`.
- Data source: Ganjoor dataset commit `e052a47d5cfcc3a5c1f7b3eb9e4e48782ff901b7` (`audit.sqlite3`).

## Findings

### 1. Which forms the corpus contains (Phase 1 reference)

We do not repeat Phase 1's poems-per-form chart. `report_forms.png` and `poem_forms.csv` already show the counts of records with exactly one whole-poem section (133,434 records in total across all text kinds):

- Six forms account for 131,095 of those 133,434 records (98.25%): Ghazal 64,998, Robaee 24,571, Masnavi 13,626, Generic 10,992, Ghete 9,088 and Ghaside 7,820. The seventh row, MultiBand, has only 589 records — Ghaside is 13.28 times larger.
- Ghazal alone is 48.71% of the 133,434 single-form records and 2.65 times the next form (Robaee, 24,571).
- Phase 1 `text_kinds.csv` reports 130,430 `verse` records out of 140,017 records overall (93.15%; the rest are `mixed` 5,238, `prose` 4,339 and `empty` 10).
- Filtering to `text_kind = 'verse'` barely changes Ghazal (64,998 to 64,995, a loss of 3 records) but removes many records from other forms (`poem_forms.csv` minus `length_by_form.csv`): Generic loses 1,737 (10,992 to 9,255), Masnavi loses 1,148 (13,626 to 12,478), Robaee loses 192 (24,571 to 24,379), Ghete loses 57 and Ghaside loses 24. A form label therefore does not always mean the record is verse.

### 2. Poem length differs strongly across forms

From `length_by_form.csv` (`../figures/length_by_form.png`, box plot on a logarithmic scale of `verse_words`; quartiles use linear interpolation and are unrounded):

| `poem_format` | `poems` | `q1` | `median` | `q3` | `max` | IQR (`q3 − q1`) | Max / median |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ghazal | 64,995 | 92.0 | 116.0 | 147.0 | 1,534 | 55.0 | 13.22× |
| Robaee | 24,379 | 25.0 | 27.0 | 29.0 | 441 | 4.0 | 16.33× |
| Masnavi | 12,478 | 131.0 | 267.0 | 516.0 | 14,554 | 385.0 | 54.51× |
| Generic | 9,255 | 15.0 | 19.0 | 52.0 | 2,869 | 37.0 | 151.00× |
| Ghete | 9,031 | 25.0 | 36.0 | 85.5 | 1,455 | 60.5 | 40.42× |
| Ghaside | 7,796 | 268.0 | 431.0 | 631.0 | 3,918 | 363.0 | 9.09× |

These six forms cover 127,934 verse poems in `length_by_form.csv` (out of 130,430 verse records in `text_kinds.csv`).

- Typical lengths are far apart. Median length runs from 19 words (`Generic`) and 27 words (`Robaee`) through 36 (`Ghete`) and 116 (`Ghazal`) to 267 (`Masnavi`) and 431 (`Ghaside`). A `Ghaside` is typically 22.68 times as long as a `Generic` poem (431 vs 19 words), a `Masnavi` is 9.89 times a `Robaee` (267 vs 27), and a `Ghazal` is 4.30 times a `Robaee` (116 vs 27).
- Some forms are tight, others span orders of magnitude. Half of all `Robaee` poems fall inside a 4-word band (Q1–Q3 = 25–29 words). By contrast, `Masnavi` spans 131–516 words at the quartiles, `Ghaside` spans 268–631, and `Ghete` has a wider quartile spread (60.5 words, 25–85.5) than `Ghazal` (55 words, 92–147) despite a lower median (36 vs 116).
- Long tails justify the log scale. Every form's maximum exceeds its median by at least 9.09 times (`Ghaside`, 3,918 vs 431). `Generic` has a small median (19) but reaches 2,869 words — 151.00 times its median — so the `Generic` label groups short pieces together with very long ones. The longest `Masnavi` (14,554 words) equals the maximum verse-word count of all 130,430 verse records in Phase 1 `descriptive_statistics.csv` (14,554).
- Across all forms pooled, Phase 1 `descriptive_statistics.csv` gives a median verse length of 103 words (Q1 30, Q3 154) for `verse` records. That single pooled median sits between very different distributions and describes none of the smaller forms well.

### 3. The ten largest poets write very different mixes of forms

The ten poets with the most `verse` poems are (in order) `saeb`, `moulavi` (Rumi), `attar` (Attar), `jami` (Jami), `bidel` (Bidel), `taleb` (Taleb Amoli), `shahnematollah` (Shah Nimatullah), `ahli` (Ahli Shirazi), `waqif` (Vaqef Lahori) and `khosro` (Amir Khusrau). Together they account for 39,589 verse poems (`forms_by_poet.csv`; `../figures/forms_by_poet.png`).

Shares of each poet's verse poems from `forms_by_poet.csv` (rounded to two decimals; unrounded rows sum to 100%). Small remaining forms with at most 1.08% in any row (`TarjeeBand`, `Takbeyt`, `TarkibBand`, `MultiBand`, `Mostazad`, `Mosammat4`, `Mosammat5`, `Mosammat8`, `ChaharPare` and `RobaeeMostazad`) are omitted from the display columns but included in `forms_by_poet.csv`:

| Poet (`poet_slug`) | Verse poems | Ghazal | Robaee | Masnavi | Generic | Ghete | Ghaside | No single form |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `saeb` (Saeb) | 9,874 | 70.73% | 0.00% | 0.34% | 28.39% | 0.10% | 0.44% | 0.00% |
| `moulavi` (Rumi) | 6,242 | 50.48% | 31.94% | 15.86% | 0.02% | 0.00% | 0.85% | 0.02% |
| `attar` (Attar) | 4,916 | 17.37% | 46.93% | 34.60% | 0.28% | 0.00% | 0.61% | 0.12% |
| `jami` (Jami) | 3,180 | 56.73% | 8.74% | 26.04% | 2.20% | 4.25% | 1.57% | 0.06% |
| `bidel` (Bidel) | 2,828 | 99.96% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| `taleb` (Taleb Amoli) | 2,789 | 66.40% | 26.75% | 0.25% | 0.00% | 2.19% | 3.05% | 0.00% |
| `shahnematollah` (Shah Nimatullah) | 2,701 | 57.65% | 11.96% | 3.48% | 19.84% | 5.44% | 1.30% | 0.00% |
| `ahli` (Ahli Shirazi) | 2,626 | 53.05% | 31.91% | 1.75% | 4.15% | 4.57% | 2.86% | 1.07% |
| `waqif` (Vaqef Lahori) | 2,235 | 59.51% | 9.35% | 0.04% | 0.00% | 30.96% | 0.00% | 0.04% |
| `khosro` (Amir Khusrau) | 2,198 | 90.72% | 0.23% | 8.74% | 0.09% | 0.00% | 0.23% | 0.00% |

- Ghazal share spans 82.59 percentage points across these ten poets: from 17.37% (Attar, 854 of 4,916 poems; 82.63% of his verse poems are not ghazals) to 99.96% (Bidel, 2,827 of 2,828 poems; only 1 poem outside `Ghazal`). Amir Khusrau (90.72%) and Saeb (70.73%) are also strongly ghazal-centred, whereas Rumi (50.48% ghazals, 49.52% other forms) and Jami (56.73% ghazals, 43.27% other forms) are much more mixed.
- Robaee (quatrain) share spans 46.93 percentage points, from 0.00% (Saeb has 0 `Robaee` verse poems, and Bidel has 0) to 46.93% (Attar, 2,307 poems — 2.70 times his 854 ghazals). Attar and Rumi (1,994 `Robaee` poems, 31.94% of his verse) together account for 64.19% of all 6,700 top-ten `Robaee` poems; Taleb Amoli is also high at 26.75% (746 poems).
- Masnavi share spans 34.60 percentage points, from 0.00% (Bidel has 0) to 34.60% (Attar, 1,701 poems). Rumi (15.86%, 990 poems) and Jami (26.04%, 828 poems) also write substantial numbers of masnavis, while Saeb (0.34%, 34 poems) and Vaqef Lahori (0.04%, 1 poem) almost never do. Attar and Rumi hold 69.12% of the top-ten group's 3,893 masnavis.
- Other forms show strong personal specialisation. Vaqef Lahori gets 30.96% of his verse poems from `Ghete` (692 poems — 59.40% of all 1,165 `Ghete` poems among these ten poets). Saeb's second-largest label is `Generic` at 28.39% (2,803 poems), followed by Shah Nimatullah's `Generic` share of 19.84% (536 poems). `Ghaside` stays small for all ten poets: its share never exceeds the maximum of 3.05% (85 poems, for Taleb Amoli).
- `No single form` is present for 5 of the 10 poets and very small everywhere: 38 poems out of 39,589 (0.10% combined), ranging from 0.00% to 1.07% (28 of 2,626 poems for Ahli Shirazi). Counting missing, blank and multi-section cases explicitly therefore does not distort the visible shares, and is safer than dropping them silently (which would change denominators) or assigning a form at random.

### 4. Why mixing forms would make poet classification misleading

These are the measured patterns behind the roadmap's decision to model one form only; the consequence for a classifier is direct:

1. **Form mix is an author fingerprint on its own.** Among these ten poets, Bidel's verse poems are 99.96% ghazals while Attar's are only 17.37% ghazals (46.93% `Robaee`, 34.60% `Masnavi`), and Saeb has 0 `Robaee` poems against Attar's 2,307 and Rumi's 1,994. A classifier that sees all forms at once can score well simply by recognising whether a text is a quatrain, a ghazal or a narrative poem and betting on the poets who write that form most often (e.g. `Robaee` → Attar or Rumi, who hold 64.19% of top-ten quatrains and whose `Robaee` shares are 46.93% and 31.94%; `Ghete` → Vaqef Lahori, whose `Ghete` share is 30.96%). Those predictions use corpus statistics about form frequency, not personal poetic style or theme.
2. **Forms differ in length by large factors, making form easy to recognise.** The typical length of the six forms spans a 22.68-fold ratio of medians (431 words for `Ghaside` down to 19 for `Generic`), and a `Masnavi` median (267) is 9.89 times a `Robaee` median (27). Attar's verse output is split between poems of median length 27 (`Robaee`, 46.93%) and 267 (`Masnavi`, 34.60%), while Bidel's is 99.96% poems of median length 116 (`Ghazal`). Word counts, metre and line-boundary patterns therefore give a model a shortcut feature that separates poets by the length of their favourite forms. In a mixed-form test set, much of the measured "poet accuracy" would measure "form accuracy" instead — the exact confounder the project question is trying to look past.
3. **Mixing forms changes both the effective class priors and the meaning of errors.** Saeb has 9,874 verse poems — 2.01 times Attar's 4,916 — yet in ghazals alone Saeb has 6,984 and Attar only 854 (an 8.18-fold gap). Overall Saeb is 24.94% of these ten poets' verse poems, and his 6,984 ghazals plus Bidel's 2,827 make up 41.32% of their 23,746 ghazals. A mixed-form model is pushed toward guessing a poet's dominant form (`Ghazal` for Bidel at 99.96%, `Robaee` for Attar at 46.93%), and its confusion matrix mixes genuine cross-poet confusion with confusion between forms of wildly different lengths. Heterogeneous catch-all labels make this worse where their shares differ by poet: `Generic` ranges from 0.00% (Bidel, Taleb Amoli, Vaqef Lahori) to 28.39% (Saeb) and stretches from 15 to 52 words between quartiles (maximum 2,869). Restricting to one form removes the form-frequency cue and the between-form length gap, so accuracy can no longer come from telling forms apart.

## Interpretation: why focusing on ghazals is justified

Keeping interpretation apart from the raw counts above, the numbers justify modelling ghazals only:

- **No other form comes close in total size.** Ghazals are 64,995 of 130,430 verse records (49.83%) and 46.42% of all 140,017 database records (`length_by_form.csv`, `text_kinds.csv`, `descriptive_statistics.csv`). Even among records of all text kinds with one whole-poem section, `Ghazal` (64,998) is 2.65 times `Robaee` (24,571) and almost half of all single-form records (`poem_forms.csv`). Almost every ghazal-labelled single-section record is verse (only 3 of 64,998 are not, per `poem_forms.csv`, `length_by_form.csv` and `filter_counts.csv`).
- **Ghazals give large samples for many poets; other forms do not.** Among the ten biggest verse poets, 9 of them have between 1,330 and 6,984 ghazals each (all except Attar, who still has 854). By comparison, `Masnavi` exceeds a thousand poems only for Attar (1,701 poems; the next highest are Rumi with 990 and Jami with 828), `Ghaside` never exceeds 85 poems for any of them, and `Ghete` is heavily concentrated in one poet (Vaqef Lahori has 692 of the group's 1,165). A multi-poet study of comparable per-poet sample sizes is realistic for ghazals and not for the alternatives.
- **The ghazal candidate funnel is already clean and well populated.** `filter_counts.csv` starts from 64,998 one-whole-poem ghazals by 163 poets. Requiring `text_kind = 'verse'` leaves 64,995 poems by 163 poets; Persian-only leaves 64,902 (163 poets); removing exact database copies leaves 64,854 (163 poets); requiring at least 4 couplets leaves 62,785 (163 poets); and requiring a poet to have at least 300 remaining poems leaves 53,372 poems across 61 poets. That yields dozens of poets with substantial sample sizes after quality filters, without needing to mix forms to reach them.
- **Fixing form narrows length spread without removing it.** A `Ghazal` has median 116 words and an interquartile range of 92–147 (IQR 55 words), close to the overall verse median of 103 (IQR 30–154) but without the 19-word and 431-word poles of other forms. Ghazal lengths still reach 1,534 words (13.22 times the median), so length still needs to be measured and controlled for rather than assumed constant — it is just no longer confounded with which form a poem belongs to.

## Guesses (hypotheses, not measured here)

- Much of any accuracy gain of a mixed-form classifier over a ghazal-only one would come from metre, line count and form-specific vocabulary rather than poetic themes. This is plausible given the 4-word `Robaee` IQR and the length ratios above, but this task did not train a classifier to test it.
- Restricting to ghazals is expected to lower raw classification accuracy while making confusions (and topic differences among misclassified poems) more interpretable. That expectation should be tested with the baseline models in later phases rather than assumed.

## Future work / use in the phase report

- Cite this note (and `length_by_form.csv`, `forms_by_poet.csv` and Phase 1 `poem_forms.csv`) in `reports/phase-2-exploration/report.md` as quantitative justification for the ghazal-only study corpus.
- Metre and source concentration within ghazals are separate tasks (`metre_id` and source checks in other Phase 2 issues); this note covers only form and verse-word length.
