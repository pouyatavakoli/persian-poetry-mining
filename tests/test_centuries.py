import pandas as pd

from poetry_mining.centuries import century_totals


def test_century_totals_orders_and_splits():
    poets = pd.DataFrame(
        {
            "poet_slug": ["a", "b", "c", "d"],
            "century": ["unknown", "10", "9", "9"],
            "date_confirmed": [False, True, True, False],
            "poems": [1, 2, 3, 4],
            "verse_words": [10, 20, 30, 40],
        }
    )
    totals = century_totals(poets)

    assert totals.index.tolist() == ["9", "10", "unknown"]
    assert totals.loc["9", ("poets", True)] == 1
    assert totals.loc["9", ("poems", False)] == 4
    assert totals.loc["10", ("verse_words", False)] == 0
    assert totals.loc["unknown", ("verse_words", False)] == 10
