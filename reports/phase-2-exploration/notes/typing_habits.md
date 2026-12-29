# Typing habits by digitisation source (P2-15)

Short findings for the Phase 2 report (issue #15). Every corpus number below comes from the CSV
files in `tables/` listed under **Source tables** (and `filter_counts.csv` for the candidate
funnel). Counts are exact. Rates (per 100 words) and percentages are rounded to two decimal
places unless more precision is stated; differences and ratios are computed from the unrounded
CSV values and then rounded.

## Bottom line

- **Raw typing habits differ a lot, and the top three differences are punctuation marks and
  diacritics/ZWNJ.** Ranked by standard deviation across the 61 poets, the three measures that
  differ most are `diacritics` (std 3.39 per 100 words), `punctuation` (2.30) and `zwnj` (1.90)
  (`typing_habits_measures.csv`). All three are plotted in `../figures/typing_habits.png`.
- **All seven raw typing marks disappear completely after cleaning.** On `text_clean`, mean and
  maximum across poets are `0.0` for `zwnj`, `diacritics`, `punctuation`, `yeh_hamza`, `waw_hamza`,
  `alef_hamza` and `heh_hamza` (`clean_mean` and `clean_max` in `typing_habits_measures.csv`).
  Not a single poet has any of these seven characters left in their `text_clean`.
- **Prefix `می` spacing survives cleaning and still varies across poets.** On `text_clean`,
  `mi_separate` runs from 0.35 to 2.57 per 100 clean words (std 0.55, 4th largest spread among all
  nine measures) and `mi_joined` from 0.04 to 1.19 (std 0.24) (`typing_habits_measures.csv`). This
  matters for classification because `می` is a function word in
  `src/poetry_mining/resources/function_words.txt` (line 155), so raw spacing habits feed clean
  function-word features.
- **Source and poet are heavily entangled.** **58 of the 61 poets (95.08%) have a single
  `source_name`**, and **13 of the 18 raw `source_name` values have a single poet**
  (`typing_habits_summary.csv`). One source, `ویکی‌درج`, supplies 30,288 of 53,372 candidate ghazals
  (56.75%) and is the most frequent source of 34 poets (`typing_habits_sources.csv`).

## What is counted and source tables

The input is `data/processed/candidates.parquet` from #6: **53,372** candidate ghazals by **61**
poets (`ghazals` and `poets` in `typing_habits_summary.csv`; funnel steps in `filter_counts.csv`).

- **Seven raw marks (`typing_measures(text)` in `src/poetry_mining/text.py`).** Computed once per
  poet on all of their `text_raw` ghazals joined with `"\n"`, per 100 whitespace-separated words
  (`text.split()`), not as an unweighted mean of per-poem rates. Keys:
  - `zwnj`: zero-width non-joiner U+200C (`‌`);
  - `diacritics`: U+064B to U+065F plus U+0670 (tatweel U+0640 is not counted);
  - `punctuation`: characters whose Unicode general category starts with `P` (so `،` U+060C,
    `«` Pi and `»` Pf count, while symbols like `+` do not);
  - `yeh_hamza`, `waw_hamza`, `alef_hamza`, `heh_hamza`: counts of `ئ` (U+0626), `ؤ` (U+0624),
    `أ` (U+0623) and `ۀ` (U+06C0) respectively.
- **Two clean-text prefix measures.** `mi_separate` counts clean tokens equal to `می` per 100
  tokens of that poet's `text_clean`. `mi_joined` counts tokens that start with `می`, are longer
  than `می` and whose remainder `token[2:]` occurs in the remainder vocabulary. That vocabulary
  is built once from all candidates' `text_clean`: every token immediately after a separate `می`
  token within a ghazal (`mi_remainders`), giving **4,352** remainder words
  (`mi_remainder_vocabulary_size` in `typing_habits_summary.csv`). Bare `می` is never counted as
  joined.
- **Per-poet `source_name` in `typing_habits.csv`** is the poet's most frequent raw `source_name`
  (ties broken alphabetically by pandas `mode()`). It is genuinely dominant for every poet: for
  the three poets who use more than one source, it still covers **99.65%** (`attar`), **97.85%**
  (`feyz`) and **91.16%** (`hafez`) of their ghazals (`percent_of_poet` in
  `typing_habits_poet_sources.csv`; minimum **91.16%** also in `min_main_source_share_percent` in
  `typing_habits_summary.csv`).

Source tables and figure:

- `typing_habits.csv` — required table, 61 rows (one per poet), UTF-8 without an index, columns
  `poet_slug, source_name, zwnj, diacritics, punctuation, yeh_hamza, waw_hamza, alef_hamza, heh_hamza, mi_separate, mi_joined`.
- `typing_habits_measures.csv` — one row per measure (9 rows): `measured_on` (`text_raw` for the
  seven marks, `text_clean` for `mi_*`), `mean`, sample `std`, `std_rank` (1 = largest std), `min`,
  `median`, `max`, `range`, `iqr`, `clean_mean` and `clean_max` on `text_clean`, `poets_with_zero`
  (on `measured_on`), and `selected` (whether plotted).
- `typing_habits_sources.csv` — 18 rows, one per raw `source_name`: `chart_group`, `chart_label`,
  `poets` (distinct poets with at least one ghazal from this source), `ghazals`, `ghazal_percent`
  of all 53,372 ghazals, and `main_source_poets` (poets for whom this is the most frequent source).
- `typing_habits_poet_sources.csv` — 64 rows `(poet_slug, source_name)` with `ghazals` and
  `percent_of_poet` (share of that poet's ghazals).
- `typing_habits_group_summary.csv` — 6 rows (one per chart group): `poets` and `mean`, `min`,
  `max` of all nine measures computed across the poets in that group (each poet weighted equally).
- `typing_habits_summary.csv` — corpus, source, chart-group and `می` token totals as `measure,value`.
- `typing_habits_mi_tokens.csv` — 15 most frequent tokens counted in `mi_joined`, with `count` and
  `percent_of_joined`.
- `../figures/typing_habits.png` — 61 poets (y axis, `poet_slug`) coloured by source group on three
  side-by-side horizontal bar panels for `diacritics`, `punctuation` and `zwnj` on `text_raw`.
  Legend labels are Latin short names because matplotlib does not shape Persian script without
  extra libraries; the exact Persian mapping is in `typing_habits_sources.csv` and below.

## 1. How many poets have one source and how many sources have one poet

From `typing_habits_summary.csv`, `typing_habits_sources.csv` and `typing_habits_poet_sources.csv`:

- **Poets with a single source: 58 of 61 (95.08%)** (`poets_with_one_source` = 58). The **3**
  remaining poets (`poets_with_multiple_sources` = 3) each use two sources:

  | Poet (`poet_slug`) | Main `source_name` (ghazals, % of poet) | Second `source_name` (ghazals, % of poet) |
  |---|---|---|
  | `attar` | `ویکی‌درج` (851, 99.65%) | `کتابخانه تصوف` (3, 0.35%) |
  | `feyz` | `کتابخانه تصوف` (957, 97.85%) | `سید صادق هاشمی` (21, 2.15%) |
  | `hafez` | `ویکی‌درج` (495, 91.16%) | `حمیدرضا محمدی` (48, 8.84%) |

- **Sources with a single poet: 13 of 18** (`sources_with_one_poet` = 13, `sources` = 18;
  **5** sources have multiple poets, `sources_with_multiple_poets` = 5). The five multi-poet
  sources are:

  | `source_name` | Chart legend label | Poets using it (`poets`) | Ghazals (`ghazals`) | Share of all ghazals (`ghazal_percent`) | Main-source poets (`main_source_poets`) |
  |---|---|---:|---:|---:|---:|
  | `ویکی‌درج` | Viki-darj | 34 | 30,288 | 56.75% | 34 |
  | `چکامه` | Chakameh | 11 | 7,674 | 14.38% | 11 |
  | `پروژهٔ بازبینی OCR` | OCR review project | 2 (`bidel`, `hazin`) | 3,744 | 7.01% | 2 |
  | `الف. رسته` | A. Rasteh | 2 (`naser`, `orfi`) | 1,205 | 2.26% | 2 |
  | `کتابخانه تصوف` | Sufi Library | 2 (`feyz`, `attar`) | 960 | 1.80% | 1 (`feyz`) |

  (Poet membership of the two 2-poet sources is also visible in the `source_name` column of
  `typing_habits.csv`.) Together Viki-darj and Chakameh cover **71.13%** of all candidate ghazals
  (sum of unrounded `ghazal_percent`).

- **Why `Other` on the figure has 11 poets while 13 sources have one poet.** Following step 4 of
  the issue, all **13** sources that appear in only one poet's ghazals are mapped to `"Other"`
  (`sources_grouped_as_other` = 13 in `typing_habits_summary.csv`). Eleven of them are their
  poet's main source, so **11** poets are in the `Other` chart group (`poets_in_other_chart_group`
  = 11). The other two single-poet sources — `حمیدرضا محمدی` (48 ghazals of `hafez`) and
  `سید صادق هاشمی` (21 ghazals of `feyz`) — are minority sources for poets whose main source is
  already Viki-darj or Sufi Library, so they have `main_source_poets` = 0 and no bar is labelled
  with them. Separately, **12** sources are the main source of exactly one poet
  (`sources_with_one_main_poet` = 12): `کتابخانه تصوف` has 2 poets using it (`feyz` and `attar`) but
  is the main source of only 1 (`feyz`). Because `کتابخانه تصوف` is not one of the 13 sources with
  one poet in the corpus, it keeps its own colour group (`Sufi Library`, 1 poet on the chart).
  In total the chart has **6** colour groups (`chart_groups` = 6): Viki-darj (34 poets), Chakameh
  (11), `Other` (11), A. Rasteh (2), OCR review project (2) and Sufi Library (1).

- **Spelling caveat on the 18 source names.** Raw `source_name` strings are counted literally.
  Two of them, `کتابخانهٔ تصوف` (1,550 ghazals, main source of `shahnematollah` only) and
  `کتابخانه تصوف` (960 ghazals), differ only by the Arabic mark `ٔ` (U+0654). Applying Phase 1's
  source-name normalisation (drop U+0654, replace ZWNJ with space, `ي`→`ی`, `ك`→`ک`, collapse
  spaces) merges them: there are **17** normalised source names (`sources_spelling_unified`) and
  **12** single-poet sources after merging (`sources_with_one_poet_spelling_unified`). This note
  and the figure use the raw `source_name` values from `candidates.parquet` as specified.

## 2. Which raw typing habits differ most (`typing_habits_measures.csv`, `typing_habits.csv`)

Rates per 100 words; `std` is sample standard deviation across the 61 poets. For `mi_separate`
and `mi_joined` (measured on `text_clean`) the values on `text_clean` are their own values.

| Measure | Measured on | Mean | Std | Std rank | Min | Median | Max | Poets with zero | Mean / max on `text_clean` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `diacritics` | `text_raw` | 1.51 | 3.39 | 1 | 0.04 | 0.75 | 25.75 | 0 | 0.0 / 0.0 |
| `punctuation` | `text_raw` | 1.77 | 2.30 | 2 | 0.02 | 0.85 | 8.78 | 0 | 0.0 / 0.0 |
| `zwnj` | `text_raw` | 2.30 | 1.90 | 3 | 0.16 | 1.73 | 11.03 | 0 | 0.0 / 0.0 |
| `mi_separate` | `text_clean` | 1.30 | 0.55 | 4 | 0.35 | 1.30 | 2.57 | 0 | 1.30 / 2.57 |
| `yeh_hamza` | `text_raw` | 0.219 | 0.296 | 5 | 0.003 | 0.054 | 1.090 | 0 | 0.0 / 0.0 |
| `mi_joined` | `text_clean` | 0.24 | 0.24 | 6 | 0.04 | 0.13 | 1.19 | 0 | 0.24 / 1.19 |
| `heh_hamza` | `text_raw` | 0.004 | 0.029 | 7 | 0.000 | 0.000 | 0.223 | 58 | 0.0 / 0.0 |
| `alef_hamza` | `text_raw` | 0.033 | 0.027 | 8 | 0.000 | 0.031 | 0.138 | 5 | 0.0 / 0.0 |
| `waw_hamza` | `text_raw` | 0.015 | 0.016 | 9 | 0.000 | 0.011 | 0.086 | 6 | 0.0 / 0.0 |

(The four hamza rows are shown to three decimal places so their small non-zero means and
standard deviations are not rounded to 0.01; the other five rows are rounded to two.)

- **Top three selection is robust to the spread statistic.** `diacritics`, `punctuation` and
  `zwnj` are also the three largest by `range` (25.71, 8.76 and 10.87 respectively) and by `iqr`
  (1.41, 2.04 and 2.35 — order by IQR is `zwnj`, `punctuation`, `diacritics`, same three-member
  set) in `typing_habits_measures.csv`. The next measure by std is `mi_separate` at **0.55**, far
  below `zwnj` (1.90). Plotting the top 3 (rather than 2) therefore shows diacritics, punctuation
  and ZWNJ on one figure with a shared poet axis.
- **Diacritics have one huge outlier and otherwise modest rates.** `hafez` has **25.75**
  diacritics per 100 words (Viki-darj main source), which is **4.04** times the next highest poet,
  `nezari` at **6.38** (`مصطفی علیزاده و دوستان`), followed by `saadi` at **5.12** (Viki-darj)
  (`diacritics` and `source_name` in `typing_habits.csv`). The median poet is only **0.75** (IQR
  1.41). At the bottom, `nasafi` (Viki-darj) has **0.04**. Every poet has some diacritics
  (`poets_with_zero` = 0), so diacritics are never literally absent — only concentrated.
- **Punctuation separates typists far more than sources do.** The highest punctuation rates are
  `helali` **8.78** (main source `علی پی‌سپار`, in `Other`), `ghasem` **8.02** (Viki-darj), `vaez`
  **7.55** (Viki-darj) and `eraghi` **7.10** (Viki-darj); the lowest is `ebneyamin` **0.02**
  (Viki-darj). Viki-darj's own poets span 0.02 to 8.02 for punctuation (`punctuation_min` and
  `punctuation_max` in `typing_habits_group_summary.csv`).
- **ZWNJ use ranges over sixty-fold across poets.** `zwnj` ranges from **0.16** (`safayee`,
  Chakameh) and **0.22** (`noorali`, Viki-darj; exact 0.216) up to **11.03** (`bidel`, OCR review
  project), with median **1.73** (`typing_habits.csv`, `typing_habits_measures.csv`; 11.03 / 0.164
  = 67.17 unrounded).
- **The four hamza-letter measures are minor except `yeh_hamza`.** `waw_hamza` (`ؤ`), `alef_hamza`
  (`أ`) and `heh_hamza` (`ۀ`) have maximums of only 0.086, 0.138 and 0.223 per 100 words;
  `heh_hamza` is literally **0** for **58** of 61 poets (`poets_with_zero` = 58) and only
  `nezari` (0.223) is above 0.01 (`typing_habits.csv`). `yeh_hamza` (`ئ`) is commoner (mean 0.22,
  max **1.09** for `habib`, Viki-darj), and its high values appear across several sources
  (`shahnematollah` 0.98 in `کتابخانهٔ تصوف`, `feyz` 0.78 in `کتابخانه تصوف`, `asiri` 0.54 and
  `khaghani` 0.50 in Viki-darj, `bolandeghbal` 0.52 in Chakameh — all in `typing_habits.csv`).

### Means by chart group (from `typing_habits_group_summary.csv`, poets weighted equally)

Latin labels map to `source_name` as in section 1; `Other` is the group of poets whose main
source appears in only one poet's ghazals (its members are a mix of 11 different single-poet
sources, so its mean is a mix of unlike sources rather than one source's habit).

| Chart group (`chart_label`) | Poets | `zwnj` mean (min–max) | `diacritics` mean (min–max) | `punctuation` mean (min–max) | `mi_separate` mean | `mi_joined` mean |
|---|---:|---:|---:|---:|---:|---:|
| Viki-darj | 34 | 2.17 (0.22–5.31) | 1.69 (0.04–25.75) | 1.81 (0.02–8.02) | 1.21 | 0.27 |
| Chakameh | 11 | 1.30 (0.16–2.10) | 1.02 (0.08–3.86) | 0.95 (0.08–3.55) | 1.26 | 0.15 |
| `Other` (11 single-poet main sources) | 11 | 3.14 (0.55–6.17) | 1.31 (0.14–6.38) | 2.11 (0.12–8.78) | 1.54 | 0.21 |
| A. Rasteh | 2 | 2.24 (0.71–3.77) | 1.77 (1.55–2.00) | 2.68 (2.24–3.12) | 1.65 | 0.13 |
| OCR review project | 2 | 5.88 (0.73–11.03) | 2.30 (2.08–2.52) | 3.50 (0.85–6.14) | 1.64 | 0.12 |
| Sufi Library (`کتابخانه تصوف`, only `feyz`) | 1 | 1.86 | 1.01 | 0.19 | 0.84 | 0.85 |

- **Some source-level differences are visible on raw text.** The OCR review project has the
  highest mean ZWNJ (5.88 vs 1.30 in Chakameh) and mean punctuation (3.50 vs 0.95 in Chakameh);
  Chakameh poets are tightly bunched at low ZWNJ (0.16–2.10) and low punctuation (0.08–3.55, mean
  0.95 vs 1.81 for Viki-darj). Sufi Library's single poet (`feyz`) has very low punctuation (0.19)
  and the highest `mi_joined` mean (0.85, equal to his own value).
- **Within-source variation is large too, so colour does not explain the chart alone.** Inside
  the OCR review project, `bidel` has ZWNJ **11.03** and punctuation **0.85**, while `hazin` from
  the *same* source has ZWNJ **0.73** and punctuation **6.14** (`typing_habits.csv`). Inside
  Viki-darj, diacritics span 0.04 (`nasafi`) to 25.75 (`hafez`) and punctuation 0.02 (`ebneyamin`)
  to 8.02 (`ghasem`). A poet's typing profile is therefore partly personal or edition-specific,
  not just a property of the named source label.

## 3. Which differences disappear after cleaning

**All seven raw typing marks disappear completely, for every poet.** In
`typing_habits_measures.csv`, `clean_mean` and `clean_max` are `0.0` for `zwnj`, `diacritics`,
`punctuation`, `yeh_hamza`, `waw_hamza`, `alef_hamza` and `heh_hamza` alike (`clean_max` = 0 means
the poet with the largest clean value is still at 0). Concretely, the following raw differences
are **gone** from `text_clean`:

1. **Diacritics differences** (25.75 vs 0.04 per 100 words, std 3.39): all vocalisation marks are
   stripped by `DIACRITICS_AND_TATWEEL` in `clean_text`. Hafez's heavy vocalisation and every
   source's diacritic rate vanish entirely.
2. **Punctuation differences** (0.02 to 8.78 per 100 words, std 2.30): `clean_text` replaces
   every character outside the 33-letter Persian alphabet (other than newline) with a space, so
   commas, semicolons, quotation marks and full stops leave no token of their own and add no
   extra words.
3. **Raw ZWNJ character counts** (0.16 to 11.03, std 1.90): no U+200C survives in `text_clean`.
4. **Hamza-bearing letter counts** (`yeh_hamza`, `waw_hamza`, `alef_hamza`, `heh_hamza`):
   `SAME_LETTER` maps `أ`→`ا`, `ؤ`→`و`, `ئ`→`ی` and `ۀ`→`ه`, and standalone hamza `ء` is removed.
   Differences between `أمیر` and `امیر`, or `مؤمن` with and without `ؤ`, are unified into the
   same clean letters instead of remaining as distinct characters.

Because `clean_text` keeps only the 33 Persian letters, spaces and line breaks (verified by
`set(cleaned) <= set(ALPHABET + " \n")` in `tests/test_text.py`), none of these seven characters
can appear in any clean token. Models fed only clean tokens cannot read punctuation rates,
diacritic density or raw hamza-letter counts directly.

## 4. Which differences remain after cleaning

**Word spacing around `می` is left untouched by cleaning and still varies markedly.**

- **`mi_separate` (per 100 words of `text_clean`):** mean **1.30**, std **0.55** (4th largest std
  of all nine measures — the most variable of the measures that survive cleaning), median
  **1.30**, IQR **0.88**, and range **0.35 to 2.57** (`typing_habits_measures.csv`). The lowest
  poets are `noorali` (0.3456, Viki-darj) and `sanaee` (0.3534, Viki-darj), the highest are
  `shahrestani` (2.5674, Viki-darj), `nasafi` (2.4216, Viki-darj) and `saeb` (2.2738, Viki-darj)
  (`typing_habits.csv`). The highest rate is **7.43** times the lowest. Group means run from
  **0.84** (Sufi Library, i.e. `feyz`) through **1.21** (Viki-darj), **1.26** (Chakameh) and
  **1.54** (`Other`) up to **1.64** (OCR review project) and **1.65** (A. Rasteh)
  (`typing_habits_group_summary.csv`). Even within Chakameh or Viki-darj, `mi_separate` spans
  0.42–2.15 and 0.35–2.57 respectively (`mi_separate_min` / `mi_separate_max`).
- **`mi_joined` (per 100 words of `text_clean`):** mean **0.24**, std **0.24**, range **0.04 to
  1.19** (from `anvari` 0.0426 to `meyli` 1.1893 in `typing_habits.csv` — a **27.90-fold** ratio).
  Group means are highest in Sufi Library (`feyz` **0.85**) and Viki-darj (**0.27**) and lowest in
  OCR review project (**0.12**) and A. Rasteh (**0.13**) (`typing_habits_group_summary.csv`).
- **Why cleaning leaves these patterns instead of unifying them.** `clean_text` replaces ZWNJ
  with an ordinary space and does not join or split words by meaning (its docstring: `میروم` typed
  as one word still differs from `می روم`, which is also what `می\u200cروم` becomes). As a result:
  - raw `می\u200cروم` (with ZWNJ) and raw `می روم` (with a typed space) **both** become clean
    `می روم` and are both counted in `mi_separate`;
  - raw `میروم` (no space, no ZWNJ) stays `میروم` and can be counted in `mi_joined`.
  Cleaning removes the *character* U+200C, but it does not erase the *spacing decision*: raw ZWNJ
  habits turn into extra clean word boundaries (extra standalone `می` tokens).

Across the whole candidate corpus there are **6,910,743** clean words (`clean_words` in
`typing_habits_summary.csv`), containing **101,152** standalone `می` tokens (`mi_exact_count`)
and **13,891** tokens counted as joined `می` (`mi_joined_token_count`).

### Why this residual difference matters for the classifier

`می` is listed in `src/poetry_mining/resources/function_words.txt` (line 155; `نمی` is line 156),
and `split_words` in `src/poetry_mining/text.py` puts every standalone `می` token into the
function-word list. The project roadmap (`docs/planning/roadmap.md`) states that the style model
uses function words. So although raw punctuation and diacritics are stripped away, differences
in how typists space the prefix `می` survive `clean_text` as differences in function-word
frequencies (and in clean word counts and token boundaries more generally). This is a concrete
channel through which digitisation habits can reach style features.

### Limitation of `mi_joined` as a pure typing measure (from `typing_habits_mi_tokens.csv`)

The remainder heuristic is string matching, not part-of-speech tagging. Because its vocabulary
of **4,352** remainders accepts any word that ever followed `می` anywhere in the candidates,
non-verb words whose ending happens to be such a remainder are counted as "joined `می`":

| Rank | Token | Meaning (approx.) | Count | Share of all 13,891 joined tokens |
|---|---|---|---:|---:|
| 1 | `میخانه` | tavern | 1,571 | 11.31% |
| 2 | `میکده` | tavern | 1,044 | 7.52% |
| 3 | `میدان` | field / square | 967 | 6.96% |
| 4 | `میکند` | he/she does (verb) | 531 | 3.82% |
| 5 | `میگون` | ambiguous form | 480 | 3.46% |
| 6 | `میسر` | remainder is `سر` | 460 | 3.31% |
| 8 | `میرم` | I go (verb) | 356 | 2.56% |
| 11 | `میزان` | balance / scale | 247 | 1.78% |
| 12 | `میهمان` | guest | 212 | 1.53% |

Rows are from `typing_habits_mi_tokens.csv` (ranks 7, 9, 10, 13, 14, 15 are omitted from this
display for brevity; all 15 are in the CSV). Together the top three tokens (`میخانه`, `میکده`,
`میدان`), all common nouns rather than verb-prefix forms, account for **3,582** of the **13,891**
joined tokens — **25.79%** — because their remainders (`خانه`, `کده`, `دان`) occur after a
standalone `می` somewhere in the corpus. Genuine verb forms such as `میکند` (531), `میرم` (356)
and `میکنی` (251, 1.81%) are counted too. So `mi_joined` mixes verb-prefix joining with word
vocabulary. `mi_separate` avoids these `میخانه`-type compound-word false positives because it
only counts exact `می` tokens, though standalone `می` itself can also be the noun "wine" rather
than the verb prefix (the issue's rule counts tokens equal to `می`, without part-of-speech
tagging).

## Interpretation (kept apart from measured findings)

- **Cleaning works as intended on surface marks.** The classifier's main raw-typing threat is not
  punctuation or diacritics themselves: cleaning removes 100% of them. Anyone evaluating
  classifier robustness on `text_clean` does not need to worry about raw punctuation frequency.
- **What survives is a boundary/wording effect, not a raw-mark effect.** By turning ZWNJ into a
  space, cleaning converts part of raw ZWNJ habits into tokenisation habits (where `می` becomes a
  separate function word and prefixes of other verbs split too, though this note only measures
  `می`). That residual effect is smaller in std on `می` measures (0.55 and 0.24) than the raw
  spreads of punctuation (2.30) and ZWNJ (1.90), but it is non-zero and poet/source-correlated.
- **Source is not a clean, single-cause label here.** With 58 of 61 poets coming from a single
  source, poet identity and source identity overlap heavily; and within a source like OCR review
  project or Viki-darj, two poets can sit at opposite extremes of ZWNJ or diacritics. Grouping 11
  poets into `Other` hides their individual sources by design for the chart; the per-poet values
  remain in `typing_habits.csv`.

## Guesses (hypotheses not tested by this task)

- **Part of `mi_joined` may be poetic theme rather than typing.** Nouns like `میخانه` (tavern) and
  `میدان` (field) belong to specific poetic themes. Poets who write more tavern or battlefield
  imagery could score higher `mi_joined` even if their typing of verbs is identical to other
  poets. This was not tested by comparing against verb-only annotations or topic models.
- **Residual `می` spacing may or may not move poet-classification accuracy much.** Function-word
  models weight all function words, and `می` is only one entry in `function_words.txt`. Whether
  `mi_separate` differences noticeably help or mislead a classifier — especially on
  minority-source test poems for `attar`, `feyz` or `hafez` — requires training models, which
  this task did not do.

## Future work for later phases

- **Function-word ablation in style modelling (Phases 3–4).** Consider evaluating function-word
  baselines with and without `می` (and checking other spacing-sensitive function words such as
  `به`, `از`, `که` if relevant) to measure how much accuracy depends on prefix spacing rather
  than grammar.
- **Within-poet source splits as a natural robustness check.** `attar`, `feyz` and `hafez` are the
  only poets with a second source in `candidates` (3, 21 and 48 ghazals respectively from their
  secondary source in `typing_habits_poet_sources.csv`). Their minority-source ghazals are too
  few for `attar` (3) to evaluate alone, but `feyz` (21) and `hafez` (48) offer a small check of
  whether a model's predictions shift when a poet's source shifts. This is a suggestion for
  later error analysis, after the project hypotheses are merged (not run here).
- **In the Phase 2 report (`report.md`):** cite `typing_habits.csv` and `typing_habits_measures.csv`
  alongside this note for the three headline facts: 58/61 single-source poets and 13 single-poet
  sources; strong raw differences led by `diacritics`, `punctuation` and `zwnj`; and complete
  removal of all seven raw marks after cleaning, with `mi_separate` and `mi_joined` remaining.
