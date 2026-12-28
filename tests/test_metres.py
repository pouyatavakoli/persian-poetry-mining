"""Unit tests for metre joins, rankings, shares, Cramér's V and metre charts.

All inputs are tiny synthetic DataFrames / dicts built here (never the real dataset).
"""

import itertools
import json
import math

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from matplotlib.figure import Figure
from scipy.stats import chi2_contingency

from poetry_mining import metres

# --- metre_name_map / read_metre_names ---------------------------------------


def test_metre_name_map_basic_and_strips_names():
    records = [
        {"Id": 8, "Rhythm": "  فاعلاتن (رمل مثمن محذوف)  "},
        {"Id": "2", "Rhythm": "هزج مثمن سالم"},
        {"Id": 3, "Rhythm": ""},
        {"Id": 4, "Rhythm": None},
    ]
    result = metres.metre_name_map(records)
    assert result == {8: "فاعلاتن (رمل مثمن محذوف)", 2: "هزج مثمن سالم"}


@pytest.mark.parametrize("bad_records", [[{"Id": 1, "Rhythm": "a"}, {"Id": 1, "Rhythm": "b"}]])
def test_metre_name_map_duplicate_id_raises(bad_records):
    with pytest.raises(ValueError, match="Duplicate metre Id"):
        metres.metre_name_map(bad_records)


def test_metre_name_map_duplicate_id_raises_even_if_first_rhythm_blank():
    with pytest.raises(ValueError, match="Duplicate metre Id"):
        metres.metre_name_map([{"Id": 5, "Rhythm": "  "}, {"Id": 5, "Rhythm": "ok"}])


@pytest.mark.parametrize(
    "records",
    [
        [{"Rhythm": "no id"}],
        [{"Id": "not-a-number", "Rhythm": "x"}],
        [{"Id": None, "Rhythm": "x"}],
        [{"Id": 1.5, "Rhythm": "x"}],
        [{"Id": float("nan"), "Rhythm": "x"}],
    ],
)
def test_metre_name_map_invalid_ids_raise(records):
    with pytest.raises(ValueError):
        metres.metre_name_map(records)


def test_read_metre_names_reads_utf8_and_bom(tmp_path):
    records = [{"Id": 1, "Rhythm": "رمل مثمن محذوف"}]
    for enc in ("utf-8", "utf-8-sig"):
        p = tmp_path / f"m_{enc}.json"
        p.write_text(json.dumps(records, ensure_ascii=False), encoding=enc)
        assert metres.read_metre_names(p) == {1: "رمل مثمن محذوف"}

    bad = tmp_path / "bad.json"
    bad.write_text('{"Id": 1}', encoding="utf-8")
    with pytest.raises(ValueError, match="JSON list"):
        metres.read_metre_names(bad)


# --- add_metre_names ---------------------------------------------------------


def test_add_metre_names_keeps_rows_order_and_missing_as_unknown():
    poems = pd.DataFrame(
        {
            "poem_id": [50, 10, 30, 20, 40, 60, 70, 80],
            "poet_slug": ["a", "a", "b", "b", "b", "c", "c", "d"],
            "metre_id": [1, 2, 99, None, pd.NA, "2", 3, 2.5],
        },
        index=[100, 101, 102, 103, 104, 105, 106, 107],
    )
    names = {1: "متر یک", 2: "متر دو", 3: "   "}
    out = metres.add_metre_names(poems, names)

    assert len(out) == len(poems)
    assert list(out["poem_id"]) == list(poems["poem_id"])
    assert list(out.index) == list(poems.index)
    assert list(out["metre"]) == [
        "متر یک",
        "متر دو",
        "unknown",
        "unknown",
        "unknown",
        "متر دو",
        "unknown",
        "unknown",
    ]
    # Original frame is untouched
    assert "metre" not in poems.columns


def test_add_metre_names_nullable_int64_like_candidates_parquet():
    poems = pd.DataFrame(
        {"metre_id": pd.array([8, None, 1, pd.NA, 8], dtype="Int64")},
        index=[9, 5, 12, 1, 0],
    )
    out = metres.add_metre_names(poems, {8: "متر هشت", 1: "متر یک"})
    assert list(out["metre"]) == ["متر هشت", "unknown", "متر یک", "unknown", "متر هشت"]
    assert list(out.index) == [9, 5, 12, 1, 0]
    assert len(out) == 5


def test_add_metre_names_empty_frame():
    poems = pd.DataFrame({"metre_id": pd.Series([], dtype="Int64")})
    out = metres.add_metre_names(poems, {1: "a"})
    assert len(out) == 0
    assert "metre" in out.columns


# --- short_metre_name, metre_counts, top_named_metres ------------------------


def test_short_metre_name():
    assert metres.short_metre_name("فاعلاتن فاعلاتن (رمل مثمن محذوف)") == "رمل مثمن محذوف"
    assert metres.short_metre_name("outer (a) ( b )") == "b"
    assert metres.short_metre_name("متر بدون پرانتز") == "متر بدون پرانتز"
    assert metres.short_metre_name("foo ()") == "foo ()"


def _labelled_poems(labels):
    return pd.DataFrame(
        {
            "poet_slug": ["p"] * len(labels),
            "metre": labels,
        }
    )


def test_metre_counts_includes_unknown_and_sums_to_100():
    poems = _labelled_poems(["a", "a", "b", "unknown", None, "  "])
    out = metres.metre_counts(poems)
    assert list(out.columns) == ["metre", "poems", "percent"]
    assert int(out["poems"].sum()) == 6
    assert out["percent"].sum() == pytest.approx(100.0)
    unknown_row = out.loc[out["metre"] == "unknown"].iloc[0]
    assert int(unknown_row["poems"]) == 3  # explicit unknown + None + whitespace


def test_top_named_metres_excludes_unknown_ties_and_rank_codes():
    # unknown has the highest raw count (6) but must not appear in top named metres.
    labels = ["unknown"] * 6 + ["b"] * 4 + ["a"] * 4 + ["c"] * 2
    poems = _labelled_poems(labels)
    lookup = {20: "b", 10: "a"}  # id -> name mapping

    top = metres.top_named_metres(poems, n=2, names=lookup)
    assert list(top.columns) == [
        "metre_code",
        "metre_id",
        "metre",
        "short_name",
        "poems",
        "percent",
        "percent_known",
    ]
    assert list(top["metre"]) == ["a", "b"]  # tie of 4 broken alphabetically; 'b' vs 'a'
    assert list(top["metre_code"]) == ["M01", "M02"]
    assert list(top["metre_id"]) == [10, 20]
    assert "unknown" not in set(top["metre"])
    # percent uses all poems (16 incl. 6 unknown); percent_known uses 10 known poems
    assert top.loc[0, "percent"] == pytest.approx(4 / 16 * 100)
    assert top.loc[0, "percent_known"] == pytest.approx(4 / 10 * 100)


def test_top_named_metres_n_larger_than_available_and_bad_n():
    poems = _labelled_poems(["a", "unknown"])
    top = metres.top_named_metres(poems, n=15)
    assert len(top) == 1
    assert list(top["metre"]) == ["a"]
    assert pd.isna(top.loc[0, "metre_id"])
    with pytest.raises(ValueError, match="at least 1"):
        metres.top_named_metres(poems, n=0)


def test_top_named_metres_empty_or_all_unknown():
    poems = _labelled_poems(["unknown", "unknown"])
    top = metres.top_named_metres(poems, n=5)
    assert len(top) == 0

    empty = metres.top_named_metres(_labelled_poems([]), n=5)
    assert len(empty) == 0
    assert list(empty.columns) == [
        "metre_code",
        "metre_id",
        "metre",
        "short_name",
        "poems",
        "percent",
        "percent_known",
    ]


# --- poet_death_order --------------------------------------------------------


def test_poet_death_order_sorts_ties_and_unknown_years_last_without_extra_rows():
    poems = pd.DataFrame(
        {
            "poet_slug": ["b", "a", "c", "z", "m", "q"],
            "poet": ["Poet B", "Poet A", "Poet C", "Poet Z", "Poet M", "Poet Q"],
            "metre": ["x"] * 6,
        }
    )
    poets = pd.DataFrame(
        {
            "poet_slug": ["a", "b", "c", "m", "z", "extra_poet_in_247_table"],
            "death_year": [1000, 999, 999, 0, np.nan, 500],
            "date_confirmed": [True, True, False, True, True, True],
        }
    )
    out = metres.poet_death_order(poems, poets)
    # 999 ties: a? no, a has 1000 -> b and c at 999 (b before c by slug), then a (1000),
    # then z/m (zero/NaN death year last, by slug m before z); q absent from poets -> last.
    assert list(out["poet_slug"]) == ["b", "c", "a", "m", "q", "z"]
    assert "extra_poet_in_247_table" not in set(out["poet_slug"])
    assert len(out) == 6
    assert pd.isna(out.loc[out["poet_slug"] == "q", "death_year"]).all()


def test_poet_death_order_duplicate_slugs_in_poets_raise():
    poems = pd.DataFrame({"poet_slug": ["a"]})
    poets = pd.DataFrame({"poet_slug": ["a", "a"], "death_year": [100, 200]})
    with pytest.raises(ValueError, match="Duplicate poet_slug"):
        metres.poet_death_order(poems, poets)


# --- poet_metre_counts / poet_metre_shares -----------------------------------


def test_poet_metre_counts_and_shares_use_all_poems_denominator():
    poems = pd.DataFrame(
        {
            "poet_slug": ["p1"] * 4 + ["p2"] * 2,
            "metre": ["m1", "m1", "unknown", "m_out", "m2", "unknown"],
        }
    )
    counts = metres.poet_metre_counts(poems, ["p2", "p1", "p_empty"], ["m1", "m2", "missing"])
    assert list(counts.index) == ["p2", "p1", "p_empty"]
    assert list(counts.columns) == ["m1", "m2", "missing"]
    assert counts.loc["p1", "m1"] == 2
    assert counts.loc["p2", "m2"] == 1
    assert int(counts.loc["p_empty"].sum()) == 0

    shares = metres.poet_metre_shares(poems, ["p1", "p2", "p_zero"], ["m1", "m2"])
    # p1 has 4 poems total: m1=2/4=0.5, m2=0 -> row sum 0.5 (0.5 is unknown+m_out)
    assert shares.loc["p1", "m1"] == pytest.approx(0.5)
    assert shares.loc["p1"].sum() == pytest.approx(0.5)
    # p2 has 2 poems: m2=1/2=0.5 (other 0.5 is unknown)
    assert shares.loc["p2", "m2"] == pytest.approx(0.5)
    assert (shares.loc["p_zero"] == 0.0).all()

    known_shares = metres.poet_metre_shares(
        poems, ["p1", "p2"], ["m1", "m_out", "m2"], denominator="known"
    )
    # p1 known poems: 3 (m1 x2, m_out x1) -> sum over all known cols = 1.0
    assert known_shares.loc["p1"].sum() == pytest.approx(1.0)
    assert known_shares.loc["p1", "m1"] == pytest.approx(2 / 3)

    with pytest.raises(ValueError, match="denominator"):
        metres.poet_metre_shares(poems, ["p1"], ["m1"], denominator="bad")


def test_poet_metre_long_table_order_columns_and_shares():
    poems = pd.DataFrame(
        {
            "poet_slug": ["b", "b", "a", "a", "a"],
            "metre": ["m2", "unknown", "m1", "m1", "m_out"],
        }
    )
    poet_order = pd.DataFrame(
        {
            "poet_slug": ["a", "b", "empty_poet"],
            "poet": ["Poet A", "Poet B", "Empty"],
            "death_year": pd.array([700, 800, pd.NA], dtype="Int64"),
        }
    )
    top = pd.DataFrame(
        {
            "metre_code": ["M01", "M02"],
            "metre_id": pd.array([1, 2], dtype="Int64"),
            "metre": ["m1", "m2"],
        }
    )
    out = metres.poet_metre_long_table(poems, poet_order, top)
    assert list(out.columns) == [
        "poet_slug",
        "poet",
        "death_year",
        "metre_code",
        "metre_id",
        "metre",
        "poems",
        "poet_poems",
        "share",
    ]
    assert len(out) == 6  # 3 poets x 2 metres
    assert list(out["poet_slug"]) == ["a", "a", "b", "b", "empty_poet", "empty_poet"]
    assert list(out["metre"]) == ["m1", "m2", "m1", "m2", "m1", "m2"]
    assert list(out["metre_code"]) == ["M01", "M02"] * 3

    # Poet a: 3 total poems, 2 in m1, 0 in m2 -> share = 2/3 and 0/3
    assert out.iloc[0]["poems"] == 2 and out.iloc[0]["poet_poems"] == 3
    assert out.iloc[0]["share"] == pytest.approx(2 / 3)
    assert out.iloc[1]["poems"] == 0 and out.iloc[1]["share"] == 0.0
    # Poet b: 2 total poems, m2 has 1 (other is unknown)
    assert out.iloc[3]["poems"] == 1 and out.iloc[3]["poet_poems"] == 2
    assert out.iloc[3]["share"] == pytest.approx(0.5)
    # Empty poet gets 0 counts, 0 totals, 0 shares (no NaN shares)
    assert not out["share"].isna().any()
    assert (out[out["poet_slug"] == "empty_poet"]["poet_poems"] == 0).all()
    assert (out[out["poet_slug"] == "empty_poet"]["share"] == 0.0).all()

    # Named axes of count/share matrices match poet_col and metre_col
    counts = metres.poet_metre_counts(poems, ["a"], ["m1"])
    assert counts.index.name == "poet_slug" and counts.columns.name == "metre"


# --- cramers_v and chi-square verification -----------------------------------


def test_cramers_v_perfect_association_is_one():
    # 2x2 diagonal (no Yates correction -> exactly 1.0)
    assert metres.cramers_v([[10, 0], [0, 20]]) == pytest.approx(1.0)
    # Multi-class diagonal 3x3 and permuted rows
    assert metres.cramers_v([[10, 0, 0], [0, 10, 0], [0, 0, 10]]) == pytest.approx(1.0)
    assert metres.cramers_v([[0, 5, 0], [0, 0, 7], [3, 0, 0]]) == pytest.approx(1.0)


def test_cramers_v_independence_is_zero():
    assert metres.cramers_v([[10, 20], [20, 40]]) == pytest.approx(0.0)
    # With an all-zero row and column present too
    assert metres.cramers_v([[10, 20, 0], [20, 40, 0], [0, 0, 0]]) == pytest.approx(0.0)


def test_cramers_v_matches_manual_formula_on_3x4_table():
    table = np.array([[10, 20, 5, 0], [4, 8, 15, 3], [2, 1, 7, 9]], dtype=float)
    chi2, p, dof, _ = chi2_contingency(table, correction=False)
    n = table.sum()
    expected = math.sqrt(chi2 / (n * (min(table.shape) - 1)))
    assert dof == (3 - 1) * (4 - 1)
    assert metres.cramers_v(table) == pytest.approx(expected)
    assert 0.0 <= metres.cramers_v(table, bias_correct=True) <= metres.cramers_v(table)


@pytest.mark.parametrize(
    "table",
    [
        [[0, 0], [0, 0]],  # all zeros
        [],  # empty
        [[5], [3]],  # one column only -> dof 0
        [[5, 3]],  # one row only -> dof 0
        [[5, 0, 0], [0, 0, 0]],  # after dropping zero col/row -> 1x1
    ],
)
def test_cramers_v_degenerate_tables_return_zero(table):
    assert metres.cramers_v(table) == 0.0


@pytest.mark.parametrize(
    "table",
    [
        [1, 2, 3],  # 1D
        [[[1]]],  # 3D
        [[1, -1], [2, 3]],  # negative
        [[1, np.nan], [2, 3]],  # nan
        [[1, np.inf], [2, 3]],  # inf
    ],
)
def test_cramers_v_invalid_tables_raise(table):
    with pytest.raises(ValueError):
        metres.cramers_v(table)


# --- metre_association_table -------------------------------------------------


def test_metre_association_table_columns_and_values_with_unknown():
    # Poet A only uses m1, poet B only uses m2 -> perfect association on known metres.
    # A also has 2 unknown poems, making overall association non-trivial.
    poems = pd.DataFrame(
        {
            "poet_slug": ["A"] * 12 + ["B"] * 10 + ["C"] * 4,
            "metre": ["m1"] * 10 + ["unknown"] * 2 + ["m2"] * 10 + ["m1", "m2", "unknown", "m2"],
        }
    )
    out = metres.metre_association_table(poems)
    assert list(out.columns) == ["measure", "value"]
    assert out["measure"].is_unique

    d = dict(zip(out["measure"], out["value"]))
    # Recompute independently with scipy
    labels_all = poems["metre"].fillna("unknown")
    ct_all = pd.crosstab(poems["poet_slug"], labels_all)
    chi2_all, _, dof_all, _ = chi2_contingency(ct_all, correction=False)
    expected_v = math.sqrt(chi2_all / (len(poems) * (min(ct_all.shape) - 1)))

    assert d["cramers_v"] == pytest.approx(expected_v)
    assert d["chi_square"] == pytest.approx(chi2_all)
    assert d["chi_square_dof"] == dof_all == (ct_all.shape[0] - 1) * (ct_all.shape[1] - 1)
    assert d["ghazals"] == 26
    assert d["known_metre_ghazals"] == 23
    assert d["unknown_metre_ghazals"] == 3
    assert d["unknown_metre_share"] == pytest.approx(3 / 26)
    assert d["unknown_metre_percent"] == pytest.approx(3 / 26 * 100)
    assert d["poets_with_unknown_metre"] == 2  # A and C have unknowns, B does not
    assert d["poets"] == 3
    assert d["named_metre_categories"] == 2
    assert d["metre_categories"] == 3

    # Known-only V uses the 23 known poems on 3 poets x 2 metres
    ct_known = pd.crosstab(
        poems.loc[labels_all != "unknown", "poet_slug"], labels_all[labels_all != "unknown"]
    )
    chi2_k, _, dof_k, _ = chi2_contingency(ct_known, correction=False)
    expected_v_k = math.sqrt(chi2_k / (23 * (min(ct_known.shape) - 1)))
    assert d["cramers_v_known_metres"] == pytest.approx(expected_v_k)
    assert 0.0 <= d["cramers_v_bias_corrected"] <= d["cramers_v"]


def test_metre_association_table_empty_input():
    poems = pd.DataFrame({"poet_slug": [], "metre": []})
    out = metres.metre_association_table(poems)
    d = dict(zip(out["measure"], out["value"]))
    assert d["ghazals"] == 0
    assert d["cramers_v"] == 0.0
    assert d["unknown_metre_share"] == 0.0


def test_metre_association_table_with_non_monotonic_index():
    poems = pd.DataFrame(
        {"poet_slug": ["a", "b", "a", "b"], "metre": ["x", "y", None, "unknown"]},
        index=[42, 7, 99, 3],
    )
    d = dict(zip(*metres.metre_association_table(poems).to_numpy().T))
    assert d["ghazals"] == 4
    assert d["unknown_metre_ghazals"] == 2


# --- poet_metre_summary ------------------------------------------------------


def test_poet_metre_summary_handles_unknown_and_top_metre():
    poems = pd.DataFrame(
        {
            "poet_slug": ["p1"] * 6 + ["p2"] * 4 + ["p3"] * 3,
            "metre": [
                "m1",
                "m1",
                "m2",
                "m2",
                "m2",
                "unknown",
                "unknown",
                "unknown",
                "m_out",
                "m_out",
                "unknown",
                "unknown",
                "unknown",
            ],
        }
    )
    order = pd.DataFrame(
        {
            "poet_slug": ["p1", "p2", "p3"],
            "poet": ["One", "Two", "Three"],
            "death_year": [700, 800, 900],
            "date_confirmed": [True, False, True],
        }
    )
    out = metres.poet_metre_summary(poems, order, ["m1", "m2"])
    assert list(out["poet_slug"]) == ["p1", "p2", "p3"]

    r1 = out.iloc[0]
    assert r1["poems"] == 6
    assert r1["known_metre_poems"] == 5
    assert r1["unknown_metre_poems"] == 1
    assert r1["top_metre"] == "m2"  # 3 vs 2, never unknown
    assert r1["top_metre_share_known"] == pytest.approx(3 / 5)
    assert r1["top_metre_share_all"] == pytest.approx(3 / 6)
    assert r1["top_metres_share_all"] == pytest.approx(5 / 6)
    assert r1["distinct_named_metres"] == 2

    r2 = out.iloc[1]
    assert r2["top_metre"] == "m_out"  # actual top named metre, even outside top_metres
    assert r2["top_metre_share_known"] == pytest.approx(1.0)
    assert r2["unknown_metre_share"] == pytest.approx(0.5)
    assert r2["top_metres_share_all"] == 0.0

    r3 = out.iloc[2]
    assert r3["top_metre"] == "unknown"  # no named metre at all
    assert r3["top_metre_share_known"] == 0.0
    assert r3["unknown_metre_share"] == pytest.approx(1.0)
    assert r3["top_metres_share_all"] == 0.0


# --- Plots (synthetic data, Agg backend, geometry checks) ---------------------


def _drawn_text_bboxes(fig):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    texts = []
    for ax in fig.axes:
        for t in (ax.title, ax.xaxis.label, ax.yaxis.label, *ax.texts):
            if t.get_visible() and t.get_text().strip():
                texts.append(t)
        if not ax.axison:
            continue
        for axis in (ax.xaxis, ax.yaxis):
            lo, hi = sorted(axis.get_view_interval())
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                loc = tick.get_loc()
                t = tick.label1
                if t.get_visible() and t.get_text().strip() and lo - 1e-9 <= loc <= hi + 1e-9:
                    texts.append(t)
    for t in fig.texts:
        if t.get_visible() and t.get_text().strip():
            texts.append(t)
    return [(t.get_text(), t.get_window_extent(renderer)) for t in texts]


def _assert_clean_layout(fig, required_substrings):
    texts = _drawn_text_bboxes(fig)
    fw, fh = fig.canvas.get_width_height()
    joined = "\n".join(t for t, _ in texts)
    for s in required_substrings:
        assert s in joined, f"Missing text {s!r} in figure"

    for (t1, b1), (t2, b2) in itertools.combinations(texts, 2):
        ix = max(0.0, min(b1.x1, b2.x1) - max(b1.x0, b2.x0))
        iy = max(0.0, min(b1.y1, b2.y1) - max(b1.y0, b2.y0))
        assert ix * iy <= 4.0, f"Overlapping texts: {t1!r} vs {t2!r}"

    for label, b in texts:
        assert b.x0 >= -1 and b.y0 >= -1 and b.x1 <= fw + 1 and b.y1 <= fh + 1, (
            f"Text outside canvas: {label!r} bbox={b.bounds} canvas={(fw, fh)}"
        )


def test_plot_top_metres_bars_labels_and_layout():
    top = pd.DataFrame(
        {
            "metre_code": ["M01", "M02", "M03"],
            "metre": ["نام متر اول", "متر دوم", "متر سوم"],
            "poems": [100, 50, 25],
            "percent": [40.0, 20.0, 10.0],
        }
    )
    fig = metres.plot_top_metres(top, total_poems=250, poet_count=4, unknown_poems=50)
    try:
        assert isinstance(fig, Figure)
        ax = fig.axes[0]
        # Bar 0 at bottom (reversed), so heights bottom-to-top are 25, 50, 100
        assert [p.get_width() for p in ax.patches] == [25, 50, 100]
        ax_bb = ax.get_window_extent(fig.canvas.get_renderer())
        for t in ax.texts:
            assert t.get_window_extent(fig.canvas.get_renderer()).x1 <= ax_bb.x1
        _assert_clean_layout(
            fig,
            ["Top 3 named metres", "Number of candidate ghazals", "unknown", "250", "100 (40.00%)"],
        )
    finally:
        plt.close(fig)


def test_plot_metre_by_poet_matrix_order_labels_and_layout():
    metres_list = ["متر الف", "متر ب", "متر ج"]
    top = pd.DataFrame(
        {
            "metre_code": ["M01", "M02", "M03"],
            "metre_id": [1, 2, 3],
            "metre": metres_list,
            "short_name": ["الف", "ب", "ج"],
            "poems": [10, 8, 6],
        }
    )
    shares = pd.DataFrame(
        [[0.4, 0.2, 0.0], [0.1, 0.1, 0.5]], index=["poet_old", "poet_new"], columns=metres_list
    )
    fig = metres.plot_metre_by_poet(
        shares,
        poet_labels=["شاعر قدیم", "شاعر جدید"],
        top=top,
        total_poems=100,
        unknown_poems=10,
        poets_with_unknown=2,
        unconfirmed_poets=1,
    )
    try:
        assert isinstance(fig, Figure)
        ax = fig.axes[0]
        img = ax.images[0]
        np.testing.assert_allclose(img.get_array(), shares.to_numpy() * 100.0)
        # imshow default: row 0 at top (origin upper), ytick 0 label = first poet
        assert img.origin == "upper"
        yticklabels = [t.get_text() for t in ax.get_yticklabels()]
        assert yticklabels == ["شاعر قدیم", "شاعر جدید"]
        xticklabels = [t.get_text() for t in ax.get_xticklabels()]
        assert xticklabels == ["M01", "M02", "M03"]
        assert ax.get_ylim()[0] > ax.get_ylim()[1]  # inverted axis = row 0 at top

        _assert_clean_layout(
            fig,
            [
                "Metre shares of the 2 candidate poets",
                "What is counted",
                "شاعر قدیم",
                "شاعر جدید",
                "M01",
                "Hijri",
            ],
        )
        # Persian labels render non-trivially (shaped glyphs, non-blank) in figure image
        fig.canvas.draw()
        buf = np.asarray(fig.canvas.buffer_rgba())
        assert (buf[:, :, :3] < 250).any()
    finally:
        plt.close(fig)


# --- CSV round-trip conventions ----------------------------------------------


def test_outputs_save_utf8_no_bom_no_index(tmp_path):
    poems = pd.DataFrame(
        {
            "poet_slug": ["الف", "ب", "الف", "ب"],
            "metre": ["متر۱", "متر۱", "unknown", "متر۲"],
        }
    )
    df = metres.metre_association_table(poems)
    path = tmp_path / "metre_association.csv"
    df.to_csv(path, index=False, encoding="utf-8")
    raw = path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    first_line = raw.decode("utf-8").splitlines()[0]
    assert first_line == "measure,value"
    assert len(first_line.split(",")) == 2
