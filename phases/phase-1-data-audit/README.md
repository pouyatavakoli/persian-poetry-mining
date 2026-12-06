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

## Requirements

- Python 3.10+
- A local clone of `ganjoor/ganjoor-data`
- Dependencies in `requirements.txt`

## Installation

Extract the ZIP, open a terminal in the extracted `ganjoor_audit/` directory, then:

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e .
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
```

## Run

Full audit (recommended for final research results):

```bash
ganjoor-audit --data ../ganjoor-data --out ./ganjoor_audit_output
```

Equivalent command without installing the console entry point:

```bash
python run.py --data ../ganjoor-data --out ./ganjoor_audit_output
```

Fast smoke test:

```bash
ganjoor-audit --data ../ganjoor-data --out ./audit_smoke --sample 5000
```

The sample is a reproducible random reservoir sample (default seed 42). For a repeatable
smoke test, keep the same source snapshot, sample size and seed.

Useful options:

```bash
# Choose a different sample seed
ganjoor-audit --data ../ganjoor-data --sample 5000 --seed 2026

# Fast first-files smoke test (not representative)
ganjoor-audit --data ../ganjoor-data --sample 500 --sample-mode first

# Commit more frequently on a low-memory / interruption-prone machine
ganjoor-audit --data ../ganjoor-data --commit-every 100

# Verbose diagnostic logging
ganjoor-audit --data ../ganjoor-data --log-level DEBUG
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

The visual style uses a restrained multi-hue palette intended for academic presentations:
poet distribution, poem length, verse counts, metre labels, metadata completeness,
verse positions, quality indicators, annotation coverage, section types and an audit
pipeline diagram. Every figure is exported in three formats.

## Data and methodological cautions

- The script preserves `text_raw`, `text_normalized` and `text_model` separately.
- Persian normalization maps common Arabic Yeh/Kaf variants, removes tatweel, applies
  Unicode NFC and collapses whitespace. Punctuation and ZWNJ are retained.
- Diacritics are removed only in `text_model`.
- Missing metre/rhyme metadata may be unannotated or inapplicable; it is not automatically
  a data defect.
- Odd verse counts and exact text duplicates are review indicators, not automatic errors.
- `PoemSummary` is retained as a field, not assumed to be ground truth. Establish its
  provenance before using it as an ML label.
- The current version does not reconcile every index shard against poem records.
- A sample is useful for pipeline testing, not corpus-wide prevalence estimates.

## Project structure

```text
ganjoor_audit/
├── ganjoor_audit/
│   ├── cli.py
│   ├── pipeline.py
│   └── modules/
│       ├── settings.py
│       ├── logging_setup.py
│       ├── discovery.py
│       ├── extract.py
│       ├── storage.py
│       ├── text.py
│       ├── audit.py
│       ├── charts.py
│       └── report.py
├── tests/
├── pyproject.toml
├── requirements.txt
├── run.py
└── README.md
```
