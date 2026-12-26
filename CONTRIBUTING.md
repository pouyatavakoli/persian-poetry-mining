# How to work on this project

## Set up once

You need Git and Python 3.12 or later.

1. Clone this repository, then install the project from its root folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

On Windows PowerShell, use `py -m venv .venv` and `.venv\Scripts\Activate.ps1` for the first two lines.

2. Follow the [audit guide](docs/audit-guide.md) to download the dataset and run the full audit. It takes 10 to 16 minutes and about 9 GB of disk space in total. Every later phase reads its database, `data/interim/audit/work/audit.sqlite3`.

You can work on shared code and its tests without step 2. Tests never need the real dataset.

## Do a task

1. Pick an open issue that is not marked as blocked, and assign it to yourself. [This list](https://github.com/pouyatavakoli/persian-poetry-mining/issues?q=is%3Aissue+is%3Aopen+-is%3Ablocked+no%3Aassignee+sort%3Acreated-asc) shows the ones that are ready. Take `priority: must` issues first, from the earliest open milestone. Each issue contains everything you need to do it.
2. Start a branch from `develop`, named after the issue, such as `p2-03-clean-text`:

```bash
git switch develop
git pull
git switch -c p2-03-clean-text
```

3. Follow the steps. If something in the issue turns out to be wrong, write a comment on it before changing the approach.
4. Run the checks. Both must pass:

```bash
ruff check .
pytest
```

5. Open a pull request **into `develop`** that names the issue, and ask a teammate to review it.
6. Squash merge it, then close the issue by hand. GitHub closes issues by itself only for pull requests into the default branch.

If a task takes much longer than two hours, stop and split it into a new issue.

## Labels

| Label | Meaning |
|---|---|
| `phase-2` to `phase-8` | The phase, which is the kind of work and the folder. The milestone is the release, which is when it is needed |
| `priority: must` | The submission needs it |
| `priority: should` | Clearly improves the result. The release can close without it |
| `priority: could` | Extra, only if time is left |
| `setup`, `data`, `analysis`, `modelling`, `validation`, `report` | The kind of work |
| `size: small` | Up to 1 hour |
| `size: medium` | 1.5 to 2 hours |
| `needs Persian reader` | Someone has to read Persian words or poems and judge them |

To add an issue, use the **Task** template.

## Branches

| Branch | Holds | Changed by |
|---|---|---|
| `master` | Finished releases, each with a tag | Merging `develop` when a release is complete |
| `develop` | Finished tasks of the current release | Squash merging one pull request per issue |
| `p2-03-clean-text` | One task | Its author |

Merge `develop` into `master` with a normal merge commit, not a squash, so the two branches keep the same history.

## Where things go

```text
src/poetry_mining/             Shared code: functions used by scripts and tests
src/poetry_mining/audit/       The Phase 1 audit tool
src/poetry_mining/resources/   Small hand-made lists, such as function words
pipelines/<phase>/             Scripts, numbered in the order they run
tests/                         Tests for the shared code
data/raw/                      The dataset, never changed. Not committed
data/interim/                  Output of the audit. Not committed
data/processed/                Tables and models built by scripts. Not committed
reports/<phase>/figures/       Charts, as PNG
reports/<phase>/tables/        Result tables, as CSV
reports/<phase>/notes/         Short findings, one file per task
reports/<phase>/report.md      The phase report
docs/                          Roadmap, data dictionary and guides
```

`<phase>` is the same name everywhere:

| Phase | Folder |
|---|---|
| 1 | `phase-1-data-audit` |
| 2 | `phase-2-exploration` |
| 3 | `phase-3-baseline` |
| 4 | `phase-4-style-models` |
| 5 | `phase-5-topics` |
| 6 | `phase-6-networks` |
| 7 | `phase-7-error-analysis` |
| 8 | `phase-8-final-report` |

## Write a script

A script in `pipelines/` reads data, calls functions from `poetry_mining` and saves results. Logic that needs a test, or that another script needs, belongs in `src/poetry_mining/`.

Take every location from `poetry_mining.paths`, never from a path typed by hand:

```python
import matplotlib.pyplot as plt
import pandas as pd

from poetry_mining.paths import PROCESSED, figures_dir, tables_dir
from poetry_mining.plotting import save_figure


def main():
    poems = pd.read_parquet(PROCESSED / "candidates.parquet")
    counts = poems["poet"].value_counts()

    tables_dir(2).mkdir(parents=True, exist_ok=True)
    counts.to_csv(tables_dir(2) / "poems_by_poet.csv")

    fig, ax = plt.subplots()
    counts.head(20).plot.barh(ax=ax)
    ax.set(title="Poets with the most ghazals", xlabel="Ghazals", ylabel="Poet")
    save_figure(fig, figures_dir(2) / "poems_by_poet.png")


if __name__ == "__main__":
    main()
```

## Rules

- **Never commit poem collections or databases.** Short quotations in reports are fine. The dataset licence is CC BY-NC-SA 4.0.
- **Use seed 42** wherever there is randomness, unless the issue says otherwise.
- **Never score a model on the test set, or read results from it,** outside #41 and #72.
- **Never compare errors with topics, clusters or networks** before the hypotheses (#66) are merged.
- **Write down the tools you use,** including AI tools, in `docs/tools-used.md` (#98).
- **Every number in a report comes from a file** in the `tables/` folder of a phase.
- **Figures** have a title, axis labels and a statement of what they count. Save them with `save_figure`.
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
