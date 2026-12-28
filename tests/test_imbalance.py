import pandas as pd
import pytest

from poetry_mining.imbalance import gini, share_of_largest


def test_share_of_largest():
    counts = pd.Series([1, 5, 3, 1])
    assert share_of_largest(counts, 2) == pytest.approx(0.8)
    assert share_of_largest(counts, 10) == 1


def test_gini_of_equal_counts_is_zero():
    assert gini(pd.Series([7, 7, 7])) == pytest.approx(0)


def test_gini_when_one_holds_everything():
    assert gini(pd.Series([0, 10, 0, 0])) == pytest.approx(0.75)


@pytest.mark.parametrize("counts", [[], [0, 0], [1, -1], [1, None]])
def test_bad_counts_are_rejected(counts):
    with pytest.raises(ValueError):
        gini(pd.Series(counts, dtype=float))


def test_share_needs_at_least_one_poet():
    with pytest.raises(ValueError):
        share_of_largest(pd.Series([1, 2]), 0)
