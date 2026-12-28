"""Totals of the poet table by century."""

import pandas as pd

MEASURES = ["poets", "poems", "verse_words"]


def century_totals(poets: pd.DataFrame) -> pd.DataFrame:
    """Return poets, poems and verse words by century, split by whether the date is confirmed.

    Rows are centuries in order of time, with "unknown" last. Columns are pairs of a measure and
    date_confirmed (True or False). Centuries without poets have no row.
    """
    totals = poets.groupby(["century", "date_confirmed"]).agg(
        poets=("poet_slug", "size"), poems=("poems", "sum"), verse_words=("verse_words", "sum")
    )
    totals = totals.unstack("date_confirmed", fill_value=0)
    columns = pd.MultiIndex.from_product([MEASURES, [True, False]])
    order = sorted(totals.index, key=lambda c: (c == "unknown", 0 if c == "unknown" else int(c)))
    return totals.reindex(index=order, columns=columns, fill_value=0)
