# Ganjoor Audit

A modular, reproducible, memory-conscious audit and preprocessing toolkit for a local
clone of [`ganjoor/ganjoor-data`](https://github.com/ganjoor/ganjoor-data).

The tool is designed for a slower machine: it parses **one poem JSON file at a time**,
writes extracted records to a disk-backed SQLite database in batches, and streams CSV
and JSONL exports. It does not load the entire corpus or all verse records into RAM.

## Highlights

- **Rich progress UI:** clean progress bars, task counters, elapsed time and stage labels.
- **Rich logging:** readable terminal logs plus a persistent plain-text `run.log`.
- **Incremental processing:** progress checkpoints and JSONL output are updated while parsing.
- **Disk-backed storage:** SQLite is the staging layer; inserts are committed in batches.
- **Streamed exports:** CSV and JSONL are written in bounded batches.
- **Presentation-ready visuals:** colorful, restrained academic charts exported as PNG,
  SVG and PDF. PNG is convenient for Marp; SVG scales cleanly; PDF is print-ready.
- **Modular source:** discovery, extraction, normalization, storage, audit, charts and
  reporting are separate modules.
- **Read-only source:** the input Ganjoor repository is never modified.
- **Reproducible sample mode:** seeded reservoir sampling, using memory proportional to
  the requested sample size rather than the corpus size.

## Results

- [Summary figures](results/audit_summary.json), [quality checks](results/tables/quality_checks.csv) and [charts](results/assets/)
- [Data dictionary](DATA_DICTIONARY.md)
- [Presentation](presentation/)

## Setup

You need Git and Python 3.10 or later. The dataset takes about 3.5 GB of disk space and a full run writes about 5 GB more.

**1. Get the dataset at the version used here.** The dataset changes over time, so other versions give different figures. Run this from the folder that contains this repository:

```bash
git clone https://github.com/ganjoor/ganjoor-data.git
```

```bash
git -C ganjoor-data checkout e052a47d5cfcc3a5c1f7b3eb9e4e48782ff901b7
```

**2. Install the tool.** Run this from `phases/phase-1-data-audit`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

On Windows PowerShell, use `py -m venv .venv` and `.venv\Scripts\Activate.ps1` for the first two lines.

**3. Run the tests:**

```bash
pytest
```

## Run

Full audit (recommended for final research results):

```bash
ganjoor-audit --data ../../../ganjoor-data --out ./ganjoor_audit_output
```

Equivalent command without installing the console entry point:

```bash
python run.py --data ../../../ganjoor-data --out ./ganjoor_audit_output
```

Fast smoke test:

```bash
ganjoor-audit --data ../../../ganjoor-data --out ./audit_smoke --sample 5000
```

The sample is a reproducible random reservoir sample (default seed 42). For a repeatable
smoke test, keep the same source snapshot, sample size and seed.

Useful options:

```bash
# Choose a different sample seed
ganjoor-audit --data ../../../ganjoor-data --sample 5000 --seed 2026

# Fast first-files smoke test (not representative)
ganjoor-audit --data ../../../ganjoor-data --sample 500 --sample-mode first

# Commit more frequently on a low-memory / interruption-prone machine
ganjoor-audit --data ../../../ganjoor-data --commit-every 100

# Verbose diagnostic logging
ganjoor-audit --data ../../../ganjoor-data --log-level DEBUG
```

## Progress and logs

The terminal shows seven stages:

1. Read manifest and reference dictionaries.
2. Discover and index source files.
3. Parse and extract records.
4. Export analytical tables.
5. Run quality and reference-integrity checks.
6. Generate charts and diagrams.
7. Write summary and HTML report.

During extraction, progress is refreshed every `--commit-every` poem files. A persistent
`progress.json` is updated at the same checkpoints. `run.log` records the detailed run
history. If the process is interrupted, the already-written logs, progress checkpoint,
and JSONL output remain useful for diagnosis. The current run is not automatically resumed;
start a new run after reviewing the log.

## Memory and performance design

- File discovery walks directories incrementally and stores paths in SQLite.
- Random sampling uses reservoir sampling, retaining only the requested sample paths.
- One poem JSON object is parsed at a time.
- Extracted rows are inserted in bounded batches; the SQLite cache is capped to about
  12 MB (SQLite cache setting, not a hard cap on all process memory).
- Verse and poem JSONL files are streamed as records are processed.
- CSV exports use `fetchmany()` rather than reading full tables into memory.
- Charts use SQL aggregates and grouped bins rather than loading full text columns.
- The largest individual poem still has to fit in memory while it is being parsed.

For especially constrained systems, use `--commit-every 100`. It may be slower but reduces
the amount of uncommitted data held by SQLite.

## Charts

Charts cover poets, poem length, verse counts, metre labels, metadata completeness, verse positions, quality indicators, annotation coverage, section types, and verse against prose. Each is exported as PNG, SVG and PDF. `assets/asset_manifest.json` states what every chart counts and what it leaves out.

## Published results

Each run collects a `results/` folder inside its output directory, with charts, summary tables and JSON files. It contains no poem text and no local paths, so it can be committed. To update the published copy, replace the `results/` folder here with it.

## Data and methodological cautions

- The script preserves `text_raw`, `text_normalized` and `text_model` separately.
- Persian normalization maps common Arabic Yeh/Kaf variants, removes tatweel, applies
  Unicode NFC and collapses whitespace. Punctuation and ZWNJ are retained.
- Diacritics are removed only in `text_model`.
- Metre and rhyme can be recorded on the poem or only on its sections. Use `metre_level` and
  `rhyme_level`; an empty poem-level value alone does not mean the information is missing.
- The corpus contains prose. Filter on `text_kind` before treating records as poetry.
- Language tags are sparse. An untagged poem is presumed, not confirmed, to be Persian.
- Odd verse counts and exact text duplicates are review indicators, not automatic errors.
- Most `PoemSummary` texts are marked by the source as AI generated. Do not use them as labels
  or features.
- The current version does not reconcile every index shard against poem records.
- A sample is useful for pipeline testing, not corpus-wide prevalence estimates.

## Project structure

```text
phase-1-data-audit/
├── ganjoor_audit/
│   ├── cli.py
│   ├── pipeline.py
│   └── modules/
│       ├── settings.py
│       ├── logging_setup.py
│       ├── provenance.py
│       ├── discovery.py
│       ├── extract.py
│       ├── storage.py
│       ├── text.py
│       ├── audit.py
│       ├── charts.py
│       └── report.py
├── presentation/
├── results/
├── tests/
├── DATA_DICTIONARY.md
├── pyproject.toml
├── requirements.txt
├── run.py
└── README.md
```
