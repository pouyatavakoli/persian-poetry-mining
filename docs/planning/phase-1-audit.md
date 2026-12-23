# Phase 1 review

Reviewed 22/12/2026 against commit `9b0d579`, the full audit output of 04/12/2026, the local dataset clone and the Phase 1 slides.

**Status:** the points under "Must fix" were addressed in version 1.1 of the audit, and the figures below come from its full run on 22/12/2026. The original Phase 1 findings are kept here as a record.

This review was written before the project moved to its current folder layout, so some files it mentions have moved.

## Verdict

The pipeline is sound and should be kept. The submission around it is not finished, and one headline finding is wrong.

| Question | Answer |
|---|---|
| Is the extraction complete? | Yes. 140,017 poems and 247 poets, equal to the counts in the dataset manifest, with 0 parse errors. |
| Is the cleaning justified? | Yes for an audit. It is not enough for modelling (see "Risks for later phases"). |
| Is it reproducible? | Partly. The code is deterministic, but the dataset version is not recorded. |
| Is the dataset documented? | Partly. There are counts and charts, but no data dictionary, and results are not in the repository. |
| Is it ready to submit? | After milestone M1, which is small. |

**What was checked.** All source files were read, the existing SQLite output was queried read-only, and all 140,017 source files were scanned for their fields. The three existing test functions pass when called directly (`pytest` is not installed in the project environment). The full pipeline was rerun afterwards as part of milestone M1.

## Must fix

### 1. The missing metre figure is misleading

The slides report 52,232 poems (37.30%) without metre and call it "a major limitation". The audit only reads the poem-level `Metre` field. Metre is also stored on each section, and most of these poems have it there.

| | Poems | Share of corpus |
|---|---:|---:|
| No poem-level metre (reported) | 52,232 | 37.3% |
| Of these, metre present on a section | 44,037 | 31.5% |
| **No metre at any level** | **8,195** | **5.9%** |

Of the 8,195, 4,334 are entirely prose, where metre does not apply. 2,953 are entirely verse and 900 are mixed. For 42,129 poems the value can be recovered without ambiguity, because the poem has one whole-poem section with one metre.

Rhyme has the same problem. 47,665 poems (34.0%) have no rhyme letters on the poem, but only 4,375 (3.1%) have none at any level.

### 2. Prose is counted as poetry

5,838,588 of 26,785,892 words (21.8%) are in `Paragraph` records, which are prose. In 7,843 records more than half the words are of this kind. Meybodi alone contributes about 2.0 million prose words. The audit charts verse positions but never says what this means, so corpus-wide word counts and length statistics mix two kinds of text.

### 3. Language is not extracted

The source has a `Language` field that the pipeline ignores. 1,772 poems carry at least one non-Persian tag, mainly Arabic and Mazandarani. Tagging is sparse, so an untagged poem is only presumed to be Persian.

### 4. Results are not in the repository

`.gitignore` excludes the output directory. Someone opening the repository sees code but no findings. The main README is only a banner.

### 5. The dataset version is not recorded

The run used dataset commit `e052a47d5cfcc3a5c1f7b3eb9e4e48782ff901b7`. The upstream dataset changes over time, so without this hash the numbers cannot be reproduced.

### 6. A slide describes a file that does not contain what it says

The "Read every chart with its scope" slide sends readers to `asset_manifest.json` for each chart's population and filters. That file only lists formats, chart names and one general note.

## Should improve

| Item | Detail |
|---|---|
| Summary provenance | The report says provenance is unknown. It is mostly known: 137,204 summaries (98.0% of poems) start with "هوش مصنوعی" ("artificial intelligence"). They must not be used as features or ground truth. |
| Line breaks | `text_normalized` and `text_model` in `poems` lose every line break. Rebuild poem text from the `verses` table when verse boundaries matter. |
| Couplet repetition | Only whole-poem duplicates are checked (372 poems). At couplet level, 12,157 of 1,535,393 couplets repeat in another poem, 5,640 of them under another poet. |
| Invisible characters | Direction marks and zero-width characters (U+202C, U+200F, U+200B and others) survive in `text_model`. |
| Word-count chart | Bars are centred on the left edge of each bin, so the first bar extends below zero. |
| `persian_char_count` | Counts the whole Arabic Unicode block, including punctuation, digits and diacritics. Rename or correct it. |
| Missing extraction | Category hierarchy and poet dates are in the source but not in the output. Both are needed later. |
| Tests | Three small tests, no test dependency declared. |
| README | Refers to extracting a ZIP, which no longer applies. |
| Small cleanup | `poems.csv` is exported twice. A few helper functions are never used. |
| Dataset licence | The clone has no licence file, but one was added upstream on 20/12/2026: CC BY-NC-SA 4.0. Credit the source, do not use it commercially, and share adapted data under the same terms. |

## Keep unchanged

- One-file-at-a-time parsing, batched SQLite writes and streamed exports. This suits a machine with under 7 GB of memory.
- Separate raw, normalised and model text.
- The conservative character normalisation.
- Treating duplicates and odd verse counts as review flags, not automatic deletions.
- Reference checks: every person, place and literary device reference resolves.
- The module layout and command-line interface.

## How invalid records were handled

Nothing was removed, which is right for an audit. Four poems have no text and 889 verse records are empty. Exclusion rules belong in the Phase 2 study corpus, where each one is stated and counted.

## Risks for later phases

These do not make Phase 1 wrong, but they would invalidate a classifier if ignored.

1. **Poet and digitisation source are almost the same variable.** Among the 62 poets with at least 300 usable ghazals, 59 come from a single source, and 13 of the 18 sources contain a single poet. Typing habits differ: zero-width non-joiners occur 11.0 times per 100 words in Bidel and 0.3 in Jami. A classifier could recognise the typist instead of the poet.
2. **Poets sign their poems.** The poet's name appears in the last four lines of 78% of Hafez's poems and 67% of Saeb's. This is a lower bound on pen-name use for poets whose pen name differs from their display name.
3. **Form is mixed with authorship.** Ghazals, quatrains and long narrative poems differ in length, metre and vocabulary.
4. **Classes are very uneven.** Poem counts run up to 9,877 (Saeb), and 26 poets have fewer than 20.
