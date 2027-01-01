"""Find the content words that each poet, and each century, uses more than the others.

Reads data/processed/candidates.parquet and tables/poets.csv. Writes
tables/distinctive_words_poets.csv, tables/distinctive_words_centuries.csv and
figures/distinctive_words.png. Centuries are lunar Hijri.
"""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure

from poetry_mining.paths import PROCESSED, figures_dir, tables_dir
from poetry_mining.plotting import save_figure
from poetry_mining.statistics import log_odds
from poetry_mining.text import load_function_words

TOP_WORDS = 20
CHART_WORDS = 10
# Well-known poets, each from a different century.
CHART_POETS = {
    "sanaee": "Sanai",
    "moulavi": "Rumi",
    "hafez": "Hafez",
    "jami": "Jami",
    "saeb": "Saeb",
    "bidel": "Bidel",
}
BAR = "#1f4e79"


def count_content_words(candidates: pd.DataFrame) -> pd.Series:
    """Return the number of occurrences of each content word by poet, indexed by both."""
    words = candidates.set_index("poet_slug")["text_clean"].str.split().explode().dropna()
    words = words[~words.isin(load_function_words())]
    return words.groupby([words.index, words]).size().rename_axis(["poet_slug", "word"])


def distinctive_words(counts: pd.Series, group: str) -> pd.DataFrame:
    """Compare each group with all others together, and return its most typical words.

    counts is indexed by group and word.
    """
    total = counts.groupby("word").sum()
    tables = []
    for name, own in counts.groupby(group):
        own = own.droplevel(group)
        others = total.sub(own, fill_value=0)
        scores = log_odds(own, others, prior=total)
        top = scores.sort_values(ascending=False, kind="stable").head(TOP_WORDS)
        tables.append(
            pd.DataFrame(
                {
                    group: name,
                    "rank": range(1, len(top) + 1),
                    "word": top.index,
                    "z_score": top.round(3).to_numpy(),
                    "count": own.reindex(top.index, fill_value=0).to_numpy(),
                }
            )
        )
    return pd.concat(tables, ignore_index=True)


def plot_poets(table: pd.DataFrame, centuries: pd.Series) -> Figure:
    """Draw the most typical words of the chosen poets, one panel each."""
    fig, axes = plt.subplots(2, 3, figsize=(12, 8.5))
    for ax, (slug, name) in zip(axes.flat, CHART_POETS.items()):
        top = table[table["poet_slug"] == slug].head(CHART_WORDS)
        ax.barh(range(len(top)), top["z_score"], color=BAR)
        ax.set_yticks(range(len(top)), top["word"], fontsize=12)
        ax.invert_yaxis()
        ax.set_title(f"{name}, {centuries[slug]}th century")
        ax.spines[["top", "right"]].set_visible(False)
    fig.supxlabel("z-score of the log-odds ratio (higher means more typical of the poet)")
    fig.supylabel("Content word")
    fig.suptitle(
        f"The {CHART_WORDS} most distinctive words of six poets\n"
        "Candidate ghazals of each poet against those of the 60 other poets, pen names included"
    )
    fig.tight_layout()
    return fig


def main():
    candidates = pd.read_parquet(
        PROCESSED / "candidates.parquet", columns=["poet_slug", "text_clean"]
    )
    poets = pd.read_csv(tables_dir(2) / "poets.csv").set_index("poet_slug")
    centuries = poets["century"]

    by_poet = count_content_words(candidates)
    century = by_poet.index.get_level_values("poet_slug").map(centuries)
    by_century = by_poet.groupby([century.rename("century"), "word"]).sum()

    poet_table = distinctive_words(by_poet, "poet_slug")
    tables = {
        "distinctive_words_poets.csv": poet_table,
        "distinctive_words_centuries.csv": distinctive_words(by_century, "century"),
    }
    for name, table in tables.items():
        table.to_csv(tables_dir(2) / name, index=False)
        print(f"{len(table)} rows: {tables_dir(2) / name}")
    print(save_figure(plot_poets(poet_table, centuries), figures_dir(2) / "distinctive_words.png"))


if __name__ == "__main__":
    main()
