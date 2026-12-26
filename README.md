<div align="center">
  <img src="assets/banner.png" width="100%" alt="Persian Poetry Mining — Ferdowsi">
</div>

# Persian Poetry Mining

A data mining project on classical Persian poetry, using the open [Ganjoor dataset](https://github.com/ganjoor/ganjoor-data).

**Research question:** can thematic clusters and lexical structures explain the errors made by a classifier that predicts which poet wrote a poem?

## Progress

| Release | Status |
|---|---|
| `v1.1` Data audit | Complete |
| `v2.0` Exploration and frozen corpus | In progress |
| `v3.0` Baseline classifier | Planned |
| `v4.0` Style models and frozen errors | Planned |
| `v5.0` Themes, and the first answer | Planned |
| `v6.0` Word networks, and the second answer | Planned |
| `v7.0` Confirmed answer | Planned |
| `v8.0` Final report | Planned |

The [roadmap](docs/planning/roadmap.md) describes every release. The tasks are in the [issues](https://github.com/pouyatavakoli/persian-poetry-mining/issues), and [CONTRIBUTING.md](CONTRIBUTING.md) explains how to pick one up.

## Phase 1 findings

The audit covers the whole dataset: 140,017 records by 247 poets, with 3,176,172 lines of text. Every file was read without errors, and the totals match the dataset's own counts.

- **About a fifth of the text is prose.** 21.8% of words come from prose, although only 6.8% of records contain any. Prose has to be separated before studying poetry.
- **Metre is available for 94.1% of records.** For about a third of the corpus it is stored on a section of the poem, not on the poem itself, so it is easy to report as missing by mistake.
- **Poets are represented very unevenly.** Saeb has 9,877 records, while 26 poets have fewer than 20.
- **Most summaries are machine written.** The source marks 98.0% of records as having an AI generated summary, so summaries are not used as evidence.
- **Few records are defective.** Four have no text, and 372 share their exact text with another record.

![Share of verse and prose in the corpus](reports/phase-1-data-audit/figures/10_verse_and_prose.png)

More detail: [charts and tables](reports/phase-1-data-audit), [data dictionary](docs/data-dictionary.md), [report](reports/phase-1-data-audit/report.pdf).

## Reproduce the results

[CONTRIBUTING.md](CONTRIBUTING.md) explains how to install the project, and the [audit guide](docs/audit-guide.md) how to get the exact dataset version and run the audit. A full run took between 10 and 16 minutes on a laptop with 7 GB of memory.

## Repository layout

```text
data/                Dataset and generated data. Not committed
docs/                Roadmap, data dictionary and audit guide
pipelines/           Numbered scripts, one folder per phase
reports/             Figures, tables, notes and report of each phase
src/poetry_mining/   Shared Python package, including the audit tool
tests/               Tests for the package
```

## Data and licence

The code is under the licence in [LICENSE](LICENSE). The poems are not included in this repository. The dataset belongs to Ganjoor and is licensed separately under [CC BY-NC-SA 4.0](https://github.com/ganjoor/ganjoor-data/blob/main/LICENSE).
