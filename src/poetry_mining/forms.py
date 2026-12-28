"""Poetic forms and poem lengths: statistics and shares behind the exploration charts.

Functions work on DataFrames rather than SQL queries, so tests never need the audit database.
`sections` is normally `load_whole_sections()`, which has one row per poem with exactly one
whole-poem section. Raw `sections` rows with a `section_type` column are accepted too: poems
with more or fewer than one whole-poem row are never given one of several forms at random.
"""

import pandas as pd

NO_SINGLE_FORM = "No single form"
LENGTH_COLUMNS = ["poem_format", "poems", "q1", "median", "q3", "max"]


def _single_section_forms(sections: pd.DataFrame) -> pd.DataFrame:
    """Return poem_id and poem_format for poems with exactly one whole-poem row.

    The result has a unique poem_id. Missing or blank form labels are kept as missing, so
    each caller can either drop them (lengths) or label them (shares per poet).
    """
    whole = sections
    if "section_type" in whole.columns:
        whole = whole.loc[whole["section_type"] == "WholePoem"]
    whole = whole[["poem_id", "poem_format"]]
    sizes = whole.groupby("poem_id")["poem_id"].transform("size")
    one = whole.loc[sizes == 1, ["poem_id", "poem_format"]].copy()
    one["poem_format"] = one["poem_format"].astype("string").str.strip().replace("", pd.NA)
    return one.reset_index(drop=True)


def verse_form_lengths(poems: pd.DataFrame, sections: pd.DataFrame) -> pd.DataFrame:
    """Return poem_format and verse_words of verse poems with one known poetic form.

    Only text_kind == 'verse' is kept. Poems with no whole-poem section, several whole-poem
    sections, no matching section record, or a missing poem_format are left out. Each poem
    appears at most once.
    """
    verse = poems.loc[poems["text_kind"] == "verse", ["poem_id", "verse_words"]]
    merged = verse.merge(
        _single_section_forms(sections), on="poem_id", how="inner", validate="one_to_one"
    )
    merged = merged.dropna(subset=["poem_format"])
    return merged.loc[:, ["poem_format", "verse_words"]].reset_index(drop=True)


def _top_form_names(lengths: pd.DataFrame, n: int) -> list[str]:
    """Return the names of the n most frequent forms, ties broken alphabetically."""
    counts = lengths.groupby("poem_format")["verse_words"].size().rename("poems").reset_index()
    counts = counts.sort_values(["poems", "poem_format"], ascending=[False, True], kind="stable")
    return counts.head(n)["poem_format"].tolist()


def length_by_form(poems: pd.DataFrame, sections: pd.DataFrame, n: int = 6) -> pd.DataFrame:
    """Return length statistics in words of verse for the n largest poetic forms.

    Columns are poem_format, poems, q1, median, q3, max. Rows are ordered by poem count
    (largest first, then alphabetically) and use only text_kind == 'verse' with a single
    whole-poem section that names a form. Quartiles use linear interpolation, unrounded.
    """
    lengths = verse_form_lengths(poems, sections)
    rows = []
    for name in _top_form_names(lengths, n):
        values = lengths.loc[lengths["poem_format"] == name, "verse_words"]
        rows.append(
            {
                "poem_format": name,
                "poems": len(values),
                "q1": values.quantile(0.25),
                "median": values.median(),
                "q3": values.quantile(0.75),
                "max": values.max(),
            }
        )
    if not rows:
        return pd.DataFrame(columns=LENGTH_COLUMNS)
    return pd.DataFrame(rows, columns=LENGTH_COLUMNS).astype({"poems": "int64", "max": "int64"})


def poet_form_counts(poems: pd.DataFrame, sections: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Return poem counts per form for the n poets with the most poems in `poems`.

    Counts cover the rows of `poems` given (pass verse-only rows for verse-only shares).
    Poems without exactly one whole-poem section (none, several, no section record at all),
    or with a missing poem_format, are counted under NO_SINGLE_FORM. Orphan section records
    for poems not in `poems` are ignored. The index is poet_slug, ordered by number of poems
    (largest first, ties alphabetical). Columns are the forms present ordered by total count
    among these poets (then alphabetically), with NO_SINGLE_FORM last.
    """
    base = poems[["poem_id", "poet_slug"]].merge(
        _single_section_forms(sections), on="poem_id", how="left", validate="one_to_one"
    )
    base["poem_format"] = base["poem_format"].fillna(NO_SINGLE_FORM)

    totals = base.groupby("poet_slug")["poem_id"].size().rename("poems").reset_index()
    totals = totals.sort_values(["poems", "poet_slug"], ascending=[False, True], kind="stable")
    poets = totals.head(n)["poet_slug"].tolist()

    selected = base.loc[base["poet_slug"].isin(poets)]
    counts = pd.crosstab(selected["poet_slug"], selected["poem_format"]).reindex(
        poets, fill_value=0
    )
    form_order = (
        selected.loc[selected["poem_format"] != NO_SINGLE_FORM]
        .groupby("poem_format")["poem_id"]
        .size()
        .rename("poems")
        .reset_index()
        .sort_values(["poems", "poem_format"], ascending=[False, True], kind="stable")[
            "poem_format"
        ]
        .tolist()
    )
    counts = counts.reindex(columns=[*form_order, NO_SINGLE_FORM], fill_value=0)
    counts.index.name = "poet_slug"
    return counts.astype("int64")


def forms_by_poet(poems: pd.DataFrame, sections: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Return each poet's form distribution as percentages of that poet's poems in `poems`.

    Each row sums to 100 (up to floating-point precision). Values are not rounded, so stacked
    bars always reach 100%.
    """
    counts = poet_form_counts(poems, sections, n=n)
    totals = counts.sum(axis=1)
    shares = counts.div(totals.where(totals > 0, 1), axis=0) * 100
    return shares.astype("float64")
