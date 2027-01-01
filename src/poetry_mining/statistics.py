"""Statistics that compare groups of poems."""

import numpy as np
import pandas as pd


def log_odds(counts_a: pd.Series, counts_b: pd.Series, prior: pd.Series) -> pd.Series:
    """Return a z-score for each word. High means typical of A, low means typical of B.

    This is the weighted log-odds ratio with an informative Dirichlet prior of Monroe, Colaresi
    and Quinn (2008), "Fightin' Words". All three inputs are counts indexed by word. The prior is
    normally the count in the whole corpus. Words missing from A or B count as 0, and the result
    has one score for each word of the prior, in the same order.
    """
    for name, counts in {"counts_a": counts_a, "counts_b": counts_b, "prior": prior}.items():
        if counts.index.has_duplicates:
            raise ValueError(f"{name} has the same word more than once.")
    unknown = counts_a.index.union(counts_b.index).difference(prior.index)
    if len(unknown) or not (prior > 0).all():
        raise ValueError("The prior needs a count above 0 for every word of A and B.")

    p = prior.astype(float)
    a = counts_a.reindex(p.index, fill_value=0) + p
    b = counts_b.reindex(p.index, fill_value=0) + p
    difference = np.log(a / (a.sum() - a)) - np.log(b / (b.sum() - b))
    return difference / np.sqrt(1 / a + 1 / b)
