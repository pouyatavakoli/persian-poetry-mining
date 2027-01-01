import numpy as np
import pandas as pd
import pytest

from poetry_mining.statistics import log_odds


def test_example():
    a = pd.Series({"گل": 50, "دل": 50})
    b = pd.Series({"گل": 5, "دل": 95})
    z = log_odds(a, b, prior=a + b)
    assert z["گل"] > 0 > z["دل"]


def test_matches_the_formula():
    a, b, prior = pd.Series({"x": 3, "y": 7}), pd.Series({"x": 4, "y": 16}), pd.Series(
        {"x": 2, "y": 5}
    )
    d = np.log((3 + 2) / (10 + 7 - 3 - 2)) - np.log((4 + 2) / (20 + 7 - 4 - 2))
    expected = d / np.sqrt(1 / (3 + 2) + 1 / (4 + 2))
    assert log_odds(a, b, prior)["x"] == pytest.approx(expected)


def test_word_used_equally_scores_zero():
    a = pd.Series({"و": 100, "گل": 10, "دل": 30})
    b = pd.Series({"و": 200, "گل": 60, "دل": 20})
    z = log_odds(a, b, a + b)
    assert z["و"] == pytest.approx(0)


def test_word_used_only_in_a_scores_highest():
    a = pd.Series({"و": 100, "گل": 20, "می": 20})
    b = pd.Series({"و": 100, "گل": 20, "دل": 20})
    z = log_odds(a, b, a.add(b, fill_value=0))
    assert z.idxmax() == "می"
    assert z.idxmin() == "دل"


def test_swapping_the_groups_changes_only_the_sign():
    a = pd.Series({"گل": 50, "دل": 50, "می": 1})
    b = pd.Series({"گل": 5, "دل": 95})
    prior = a.add(b, fill_value=0)
    pd.testing.assert_series_equal(log_odds(a, b, prior), -log_odds(b, a, prior))


def test_keeps_the_words_and_order_of_the_prior():
    prior = pd.Series({"می": 5, "گل": 5, "دل": 5})
    z = log_odds(pd.Series({"دل": 2}), pd.Series({"گل": 2}), prior)
    assert z.index.tolist() == ["می", "گل", "دل"]
    assert np.isfinite(z).all()


@pytest.mark.parametrize("prior", [{"گل": 5}, {"گل": 5, "دل": 0}])
def test_prior_must_cover_every_word(prior):
    with pytest.raises(ValueError, match="prior needs a count"):
        log_odds(pd.Series({"گل": 1, "دل": 1}), pd.Series({"گل": 1}), pd.Series(prior))


def test_repeated_words_are_rejected():
    repeated = pd.Series([1, 2], index=["گل", "گل"])
    with pytest.raises(ValueError, match="counts_a"):
        log_odds(repeated, pd.Series({"گل": 1}), pd.Series({"گل": 4}))
