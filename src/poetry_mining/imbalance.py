"""How unevenly the poems are spread over poets."""

import numpy as np
import pandas as pd


def _checked(counts: pd.Series) -> np.ndarray:
    """Return the counts as a sorted array, or raise if they cannot be compared."""
    values = np.sort(np.asarray(counts, dtype=float))
    if np.isnan(values).any() or (values < 0).any() or values.sum() <= 0:
        raise ValueError("Give counts that are not negative or missing, and not all zero.")
    return values


def share_of_largest(counts: pd.Series, n: int) -> float:
    """Return the share of the total that the n largest counts hold, from 0 to 1."""
    values = _checked(counts)
    if n < 1:
        raise ValueError(f"n must be at least 1, not {n}.")
    return float(values[-n:].sum() / values.sum())


def gini(counts: pd.Series) -> float:
    """Return the Gini coefficient of the counts.

    0 means all counts are equal. If one of k counts holds everything, the result is (k - 1) / k,
    which approaches 1 as k grows.
    """
    values = _checked(counts)
    size = len(values)
    weights = 2 * np.arange(1, size + 1) - size - 1
    return float(weights @ values / (size * values.sum()))
