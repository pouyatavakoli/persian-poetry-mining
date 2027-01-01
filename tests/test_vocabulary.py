import numpy as np
import pandas as pd
import pytest

from poetry_mining.vocabulary import (
    fit_line,
    fit_zipf,
    minimum_count_table,
    vocabulary_growth,
    word_counts,
)


def test_word_counts_orders_by_count_then_word():
    table = word_counts([["گل", "گل", "دل"], ["گل", "باغ"], []])
    assert list(table.columns) == ["word", "count", "poems"]
    assert table.values.tolist() == [["گل", 3, 2], ["باغ", 1, 1], ["دل", 1, 1]]


def test_word_counts_without_words():
    table = word_counts([[], []])
    assert table.empty
    assert list(table.columns) == ["word", "count", "poems"]


def test_fit_line_finds_a_power_law():
    x = np.array([1, 10, 100, 1000])
    slope, intercept = fit_line(x, 5 * x**0.5)
    assert slope == pytest.approx(0.5)
    assert 10**intercept == pytest.approx(5)


def test_fit_zipf_uses_only_the_chosen_ranks():
    counts = 1e6 / np.arange(1, 101)
    counts[:9] = 1e9  # would change the slope if it were used
    counts[50:] = 1
    slope, intercept = fit_zipf(counts, 10, 50)
    assert slope == pytest.approx(-1)
    assert 10**intercept == pytest.approx(1e6)


@pytest.mark.parametrize(("first", "last"), [(0, 3), (2, 2), (1, 5)])
def test_fit_zipf_rejects_ranks_that_do_not_exist(first, last):
    with pytest.raises(ValueError, match="do not fit 4 words"):
        fit_zipf([4, 3, 2, 1], first, last)


def test_vocabulary_growth_counts_each_word_once():
    growth = vocabulary_growth([["گل", "دل"], ["گل"], [], ["باغ", "باغ"]])
    assert growth["words"].tolist() == [2, 3, 3, 5]
    assert growth["distinct_words"].tolist() == [2, 2, 2, 3]


def test_minimum_count_table():
    table = minimum_count_table(pd.Series([6, 3, 1]), [1, 3, 7])
    assert table["words"].tolist() == [3, 2, 0]
    assert table["share_of_text"].tolist() == pytest.approx([1, 0.9, 0])
