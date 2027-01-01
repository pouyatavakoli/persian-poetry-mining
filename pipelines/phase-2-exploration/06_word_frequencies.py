"""Check that the candidate ghazals follow Zipf's and Heaps' laws, and measure their vocabulary.

Reads data/processed/candidates.parquet. Writes figures/zipf.png, figures/vocabulary_growth.png,
tables/top_content_words.csv, tables/word_summary.csv and tables/minimum_counts.csv.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import StrMethodFormatter

from poetry_mining.paths import PROCESSED, figures_dir, tables_dir
from poetry_mining.plotting import save_figure
from poetry_mining.text import load_function_words
from poetry_mining.vocabulary import (
    fit_line,
    fit_zipf,
    minimum_count_table,
    vocabulary_growth,
    word_counts,
)

SEED = 42
ZIPF_RANKS = (10, 10_000)
TOP_WORDS = 50
MINIMUM_COUNTS = [1, 2, 3, 5, 10, 20, 50, 100]

DATA, FIT = "#1f4e79", "#d1495b"


def plot_zipf(counts: pd.Series, slope: float, intercept: float, poems: int) -> Figure:
    """Plot frequency against rank, with the fitted line over the ranks it was fitted to."""
    ranks = np.arange(1, len(counts) + 1)
    first, last = ZIPF_RANKS
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.loglog(ranks, counts, color=DATA, linewidth=2, label="Words of the corpus")
    ends = np.array([first, last])
    ax.loglog(
        ends,
        10**intercept * ends**slope,
        color=FIT,
        linestyle="--",
        linewidth=2,
        label=f"Line fitted to ranks {first:,} to {last:,}, slope {slope:.2f}",
    )
    ax.set_title(
        f"Word frequency against rank\n{counts.sum():,} words in {poems:,} candidate ghazals"
    )
    ax.set_xlabel("Rank of the word (1 is the most frequent)")
    ax.set_ylabel("Occurrences of the word")
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.grid(alpha=0.3)
    ax.legend()
    return fig


def plot_growth(growth: pd.DataFrame, slope: float, intercept: float) -> Figure:
    """Plot distinct words against words read, with the fitted curve."""
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.plot(growth["words"], growth["distinct_words"], color=DATA, linewidth=2, label="Corpus")
    ax.plot(
        growth["words"],
        10**intercept * growth["words"] ** slope,
        color=FIT,
        linestyle="--",
        label=f"Heaps' law, exponent {slope:.2f}",
    )
    ax.set_title(
        f"Growth of the vocabulary\n{len(growth):,} candidate ghazals in random order (seed {SEED})"
    )
    ax.set_xlabel("Words read")
    ax.set_ylabel("Distinct words seen")
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.grid(alpha=0.3)
    ax.legend(loc="lower right")
    return fig


def main():
    candidates = pd.read_parquet(PROCESSED / "candidates.parquet", columns=["text_clean"])
    # text_clean is already clean, so splitting it gives the same words as tokenize().
    poems = candidates["text_clean"].str.split()

    words = word_counts(poems)
    zipf_slope, zipf_intercept = fit_zipf(words["count"], *ZIPF_RANKS)
    growth = vocabulary_growth(poems.sample(frac=1, random_state=SEED))
    heaps_slope, heaps_intercept = fit_line(growth["words"], growth["distinct_words"])

    is_function_word = words["word"].isin(load_function_words())
    total = int(words["count"].sum())
    half, nine_tenths = (
        growth.iloc[growth["words"].searchsorted(total * share)] for share in (0.5, 0.9)
    )
    last_tenth = growth.iloc[-1] - nine_tenths
    summary = {
        "ghazals": len(poems),
        "total_words": total,
        "vocabulary": len(words),
        "words_used_once": int((words["count"] == 1).sum()),
        "share_used_once": (words["count"] == 1).mean(),
        "share_of_text_function_words": words.loc[is_function_word, "count"].sum() / total,
        "zipf_slope": zipf_slope,
        "zipf_slope_ranks_10_to_1000": fit_zipf(words["count"], 10, 1_000)[0],
        "zipf_slope_ranks_1000_to_10000": fit_zipf(words["count"], 1_000, 10_000)[0],
        "heaps_exponent": heaps_slope,
        "vocabulary_after_half_the_text": int(half["distinct_words"]),
        "new_words_per_1000_in_last_tenth": 1000
        * last_tenth["distinct_words"]
        / last_tenth["words"],
    }
    tables = {
        "top_content_words.csv": words[~is_function_word].head(TOP_WORDS),
        # As objects, so that whole numbers stay whole.
        "word_summary.csv": pd.DataFrame(
            {"measure": summary.keys(), "value": pd.Series(summary.values(), dtype=object)}
        ),
        "minimum_counts.csv": minimum_count_table(words["count"], MINIMUM_COUNTS),
    }
    tables_dir(2).mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(tables_dir(2) / name, index=False)
        print(f"{len(table)} rows: {tables_dir(2) / name}")

    figures = {
        "zipf.png": plot_zipf(words["count"], zipf_slope, zipf_intercept, len(poems)),
        "vocabulary_growth.png": plot_growth(growth, heaps_slope, heaps_intercept),
    }
    for name, figure in figures.items():
        print(save_figure(figure, figures_dir(2) / name))


if __name__ == "__main__":
    main()
