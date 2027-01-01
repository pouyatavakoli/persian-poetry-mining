"""Word frequencies, and how the vocabulary grows as more poems are read."""

from collections import Counter
from collections.abc import Iterable, Sequence

import numpy as np
import pandas as pd


def word_counts(poems: Iterable[list[str]]) -> pd.DataFrame:
    """Count every word of the poems, each given as a list of words.

    Returns word, count (occurrences) and poems (poems that contain it), the most frequent word
    first. Words with the same count are in alphabetical order.
    """
    counts, containing = Counter(), Counter()
    for words in poems:
        counts.update(words)
        containing.update(set(words))
    table = pd.DataFrame({"word": list(counts), "count": list(counts.values())})
    table["poems"] = table["word"].map(containing).astype("int64")
    return table.sort_values(["count", "word"], ascending=[False, True], ignore_index=True)


def fit_line(x: Sequence[float], y: Sequence[float]) -> tuple[float, float]:
    """Return the slope and the intercept of log10(y) against log10(x), by least squares."""
    slope, intercept = np.polyfit(np.log10(x), np.log10(y), 1)
    return float(slope), float(intercept)


def fit_zipf(counts: Sequence[int], first: int, last: int) -> tuple[float, float]:
    """Fit log10(count) against log10(rank), for the ranks from first to last, both included.

    The counts must be in descending order, so that the first one has rank 1.
    """
    if not 1 <= first < last <= len(counts):
        raise ValueError(f"Ranks {first} to {last} do not fit {len(counts)} words.")
    return fit_line(np.arange(first, last + 1), np.asarray(counts)[first - 1 : last])


def vocabulary_growth(poems: Iterable[list[str]]) -> pd.DataFrame:
    """Return the words read and the distinct words seen after each poem, in the given order."""
    seen, total, rows = set(), 0, []
    for words in poems:
        total += len(words)
        seen.update(words)
        rows.append((total, len(seen)))
    return pd.DataFrame(rows, columns=["words", "distinct_words"])


def minimum_count_table(counts: pd.Series, thresholds: Iterable[int]) -> pd.DataFrame:
    """Return how many words, and which share of the text, is left with each minimum count."""
    total = counts.sum()
    rows = [
        (minimum, int((counts >= minimum).sum()), float(counts[counts >= minimum].sum() / total))
        for minimum in thresholds
    ]
    return pd.DataFrame(rows, columns=["minimum_count", "words", "share_of_text"])
