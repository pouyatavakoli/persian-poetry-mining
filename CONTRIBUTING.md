# How to work on this project

## Set up once

1. Follow the [Phase 1 guide](phases/phase-1-data-audit/README.md) to download the dataset and run the full audit. It takes 10 to 16 minutes and about 9 GB of disk space in total. Every later phase reads its database:
   `phases/phase-1-data-audit/ganjoor_audit_output/work/audit.sqlite3`
2. Once task P2-01 is done, install the shared package from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Do a task

1. Pick an open issue whose "Depends on" issues are all closed, and assign it to yourself.
2. Create a branch named after it, such as `p2-03-clean-text`.
3. Follow the steps. If something in the issue turns out to be wrong, write a comment on it before changing the approach.
4. Run `pytest`, then open a pull request with `Closes #<issue number>` in its description.
5. Ask a teammate to review it.

If a task takes much longer than two hours, stop and split it into a new issue.

## Where things go

```text
poetry_mining/             Shared code used by more than one phase
poetry_mining/resources/   Small hand-made lists, such as function words
tests/                     Tests for the shared code
data/processed/            Generated data. Never committed
phases/phase-N-name/       Scripts, numbered in the order they run
phases/phase-N-name/results/   Tables and figures. Committed
phases/phase-N-name/report.md  The phase report
```

| Phase | Folder |
|---|---|
| 2 | `phases/phase-2-exploration` |
| 3 | `phases/phase-3-baseline` |
| 4 | `phases/phase-4-style-models` |
| 5 | `phases/phase-5-topics` |
| 6 | `phases/phase-6-networks` |
| 7 | `phases/phase-7-error-analysis` |
| 8 | `phases/phase-8-final-report` |

## Rules

- **Never commit poem collections or databases.** Short quotations in reports are fine. The dataset licence is CC BY-NC-SA 4.0.
- **Use seed 42** wherever there is randomness.
- **Never score a model on the test set, or read results from it,** outside tasks P4-11 and P7-07.
- **Every number in a report comes from a file** in a `results/` folder.
- **Figures** have a title, axis labels and a statement of what they count. Save them as PNG.
- **Reports** keep findings, guesses and future work apart.
- **Commit messages** follow [Conventional Commits](https://www.conventionalcommits.org), for example `feat(phase-2): add text cleaning`.

## Words used in the issues

| Word | Meaning |
|---|---|
| Couplet (beyt) | Two half-lines (hemistichs). In the database, two verses with the same `couplet_index` |
| Ghazal | Short lyric poem with one rhyme, usually signed near the end |
| Pen name (takhallos) | The name a poet uses to sign a poem |
| Radif | Word or phrase repeated after the rhyme at the end of each couplet |
| Function word | Grammatical word such as "از" or "که". Shows style more than theme |
| Development set | The 80% of poems used for training and cross-validation |
| Out-of-fold prediction | Prediction for a poem by a model that was not trained on it |
