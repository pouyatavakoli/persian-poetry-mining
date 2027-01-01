import importlib.util

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import pytest

from poetry_mining.forms import (
    LENGTH_COLUMNS,
    NO_SINGLE_FORM,
    forms_by_poet,
    length_by_form,
    poet_form_counts,
    verse_form_lengths,
)
from poetry_mining.paths import ROOT


def make_poems(rows):
    """rows: list of (poem_id, poet_slug, text_kind, verse_words)."""
    return pd.DataFrame(rows, columns=["poem_id", "poet_slug", "text_kind", "verse_words"])


def make_sections(rows):
    """rows: list of (poem_id, poem_format) or (poem_id, section_type, poem_format)."""
    if all(len(row) == 2 for row in rows):
        frame = pd.DataFrame(rows, columns=["poem_id", "poem_format"])
        frame["section_type"] = "WholePoem"
        return frame
    return pd.DataFrame(rows, columns=["poem_id", "section_type", "poem_format"])


def test_length_uses_only_verse_and_one_named_section():
    poems = make_poems(
        [
            (1, "a", "verse", 10),
            (2, "a", "verse", 20),
            (3, "a", "prose", 0),
            (4, "a", "mixed", 500),
            (5, "a", "verse", 30),
            (6, "a", "verse", 40),
            (7, "a", "verse", 50),
            (8, "a", "verse", 60),
            (9, "a", "verse", 70),
        ]
    )
    sections = make_sections(
        [
            (1, "WholePoem", "Ghazal"),
            (1, "Couplet", "Masnavi"),  # non-whole-poem rows do not add a section count
            (2, "WholePoem", "Ghazal"),
            (3, "WholePoem", "Ghazal"),  # prose, so not counted
            (4, "WholePoem", "Ghazal"),  # mixed text kind, so not counted
            (5, "WholePoem", "Masnavi"),
            (5, "WholePoem", "Robaee"),  # two whole-poem sections: form is ambiguous
            # poem 6 has no whole-poem section at all
            (7, "WholePoem", None),  # whole-poem section without a form label
            (8, "WholePoem", "   "),  # blank form label
            (99, "WholePoem", "Ghazal"),  # orphan section for a poem not in poems
        ]
    )

    lengths = verse_form_lengths(poems, sections)
    assert lengths.to_dict("records") == [
        {"poem_format": "Ghazal", "verse_words": 10},
        {"poem_format": "Ghazal", "verse_words": 20},
    ]

    table = length_by_form(poems, sections, n=6)
    assert list(table.columns) == LENGTH_COLUMNS
    assert table.to_dict("records") == [
        {"poem_format": "Ghazal", "poems": 2, "q1": 12.5, "median": 15.0, "q3": 17.5, "max": 20}
    ]


def test_multiple_sections_missing_from_loaded_sections_get_no_single_form():
    # load_whole_sections() omits poems with 0 or several whole-poem sections; a left join
    # must keep those poems once and label them No single form rather than dropping them.
    poems = make_poems(
        [
            (1, "saeb", "verse", 50),
            (2, "saeb", "verse", 60),
            (3, "saeb", "verse", 70),
            (4, "saadi", "verse", 80),
        ]
    )
    loaded_sections = pd.DataFrame(
        {"poem_id": [1, 4], "poem_format": ["Ghazal", "Robaee"]}
    )

    counts = poet_form_counts(poems, loaded_sections, n=10)
    assert list(counts.index) == ["saeb", "saadi"]
    assert counts.loc["saeb", "Ghazal"] == 1
    assert counts.loc["saeb", NO_SINGLE_FORM] == 2
    assert counts.loc["saeb"].sum() == 3
    assert counts.loc["saadi", "Robaee"] == 1
    assert counts.loc["saadi"].sum() == 1


def test_correct_statistics_quartiles_in_words_not_rounded():
    values = [5, 11, 19, 23, 47, 100, 210]  # q1=15, median=23, q3=73.5 under linear interpolation
    poems = make_poems(
        [(i, "p", "verse", w) for i, w in enumerate(values, start=1)]
        + [(100 + i, "p", "verse", w) for i, w in enumerate([1, 2, 4, 8], start=1)]
    )
    sections = make_sections(
        [(i, "Masnavi") for i in range(1, len(values) + 1)]
        + [(100 + i, "Robaee") for i in range(1, 5)]
    )

    table = length_by_form(poems, sections).set_index("poem_format")
    assert list(table.columns) == ["poems", "q1", "median", "q3", "max"]
    row = table.loc["Masnavi"]
    assert row["poems"] == 7
    assert row["q1"] == pytest.approx(15.0)  # position 0.25*(7-1) = 1.5 -> between 11 and 19
    assert row["median"] == pytest.approx(23.0)
    assert row["q3"] == pytest.approx(73.5)  # position 4.5 -> between 47 and 100
    assert row["max"] == 210

    r = table.loc["Robaee"]
    assert r["poems"] == 4
    assert r["q1"] == pytest.approx(1.75)
    assert r["median"] == pytest.approx(3.0)
    assert r["q3"] == pytest.approx(5.0)
    assert r["max"] == 8


def test_top_six_forms_selected_by_size_and_ordered():
    rows = []
    section_rows = []
    pid = 1
    # Eight forms with sizes 80 down to 10, listed in reverse alphabetical size order input.
    expected = []
    for name, size in [
        ("Robaee", 30),
        ("Ghaside", 50),
        ("Masnavi", 70),
        ("Ghazal", 90),
        ("Ghete", 40),
        ("Generic", 60),
        ("Dobeyti", 20),
        ("TarkibBand", 10),
    ]:
        expected.append((name, size))
        for k in range(size):
            rows.append((pid, "p", "verse", 10 + k))
            section_rows.append((pid, name))
            pid += 1
    # Many poems with missing form must not displace a real form from the top six.
    for extra in range(500):
        rows.append((pid, "p", "verse", 999))
        section_rows.append((pid, None))
        pid += 1

    table = length_by_form(make_poems(rows), make_sections(section_rows))
    expected_order = [name for name, _ in sorted(expected, key=lambda x: -x[1])[:6]]
    assert table["poem_format"].tolist() == expected_order
    assert table["poems"].tolist() == sorted([s for _, s in expected], reverse=True)[:6]
    assert len(table) == 6


def test_top_six_when_fewer_than_six_forms_and_ties():
    poems = make_poems([(1, "p", "verse", 5), (2, "p", "verse", 6), (3, "p", "verse", 7)])
    sections = make_sections([(1, "Robaee"), (2, "Ghazal"), (3, "Masnavi")])
    table = length_by_form(poems, sections, n=6)
    assert table["poem_format"].tolist() == ["Ghazal", "Masnavi", "Robaee"]


def test_top_ten_poets_by_poem_count_and_percentage_totals():
    rows = []
    section_rows = []
    pid = 1
    # 12 poets: poet_01 has 24 poems, poet_02 has 23, ..., poet_12 has 2.
    totals = {}
    for rank in range(1, 13):
        slug = f"poet_{rank:02d}"
        n_poems = 26 - 2 * rank  # 24, 22, ..., 2
        totals[slug] = n_poems
        for j in range(n_poems):
            rows.append((pid, slug, "verse", 20))
            # Alternate named form and no-form section so No single form is non-trivial.
            section_rows.append((pid, "Ghazal" if j % 2 == 0 else None))
            pid += 1

    poems = make_poems(rows)
    sections = make_sections(section_rows)
    counts = poet_form_counts(poems, sections, n=10)
    shares = forms_by_poet(poems, sections, n=10)

    expected_poets = [f"poet_{r:02d}" for r in range(1, 11)]
    assert list(counts.index) == expected_poets
    assert list(shares.index) == expected_poets
    assert "poet_11" not in shares.index and "poet_12" not in shares.index

    for poet in expected_poets:
        assert shares.loc[poet].sum() == pytest.approx(100.0)
        expected_pct = 100 * (totals[poet] / 2) / totals[poet]
        assert shares.loc[poet, "Ghazal"] == pytest.approx(expected_pct)
        assert shares.loc[poet, NO_SINGLE_FORM] == pytest.approx(expected_pct)


def test_missing_join_records_never_duplicate_poems_or_change_totals():
    poems = make_poems(
        [
            (1, "p1", "verse", 40),
            (2, "p1", "verse", 50),
            (3, "p2", "verse", 60),
        ]
    )
    # Sections includes orphan IDs and duplicated non-whole-poem sections for poem 1.
    sections = make_sections(
        [
            (1, "WholePoem", "Ghazal"),
            (1, "Couplet", None),
            (1, "Couplet", None),
            (500, "WholePoem", "Masnavi"),
            (501, "WholePoem", "Ghazal"),
            (502, "WholePoem", "Masnavi"),
            (502, "WholePoem", "Robaee"),
        ]
    )

    shares = forms_by_poet(poems, sections, n=10)
    assert len(shares) == 2
    # Poem 2 of poet p1 is missing from sections, so p1 has 1 of 2 poems in each bucket.
    assert shares.loc["p1", "Ghazal"] == pytest.approx(50.0)
    assert shares.loc["p1", NO_SINGLE_FORM] == pytest.approx(50.0)
    assert shares.loc["p2", NO_SINGLE_FORM] == pytest.approx(100.0)
    for total in shares.sum(axis=1):
        assert total == pytest.approx(100.0)

    lengths = length_by_form(poems, sections, n=6)
    assert lengths.to_dict("records") == [
        {"poem_format": "Ghazal", "poems": 1, "q1": 40.0, "median": 40.0, "q3": 40.0, "max": 40}
    ]


def test_blank_or_missing_form_and_couplet_only_rows_count_as_no_single_form():
    poems = make_poems(
        [
            (1, "p", "verse", 40),
            (2, "p", "verse", 40),
            (3, "p", "verse", 40),
            (4, "p", "verse", 40),
        ]
    )
    sections = make_sections(
        [
            (1, "WholePoem", "Ghazal"),
            (2, "WholePoem", None),
            (3, "WholePoem", "   "),
            (4, "Couplet", "Ghazal"),  # only a couplet section, no whole-poem section
        ]
    )

    shares = forms_by_poet(poems, sections, n=10)
    assert list(shares.columns) == ["Ghazal", NO_SINGLE_FORM]
    assert shares.loc["p", "Ghazal"] == pytest.approx(25.0)
    assert shares.loc["p", NO_SINGLE_FORM] == pytest.approx(75.0)

    table = length_by_form(poems, sections, n=6)
    assert table["poem_format"].tolist() == ["Ghazal"]
    assert table.loc[0, "poems"] == 1


def test_poet_counts_use_given_poems_rows_so_caller_can_pass_verse_only():
    poems = make_poems(
        [
            (1, "a", "verse", 30),
            (2, "a", "verse", 30),
            (3, "a", "prose", 0),
            (4, "b", "prose", 0),
            (5, "b", "prose", 0),
            (6, "b", "prose", 0),
            (7, "b", "prose", 0),
        ]
    )
    sections = make_sections([(1, "Ghazal"), (3, "Masnavi"), (4, "Robaee")])
    verse_only = poems.loc[poems["text_kind"] == "verse"]

    all_counts = poet_form_counts(poems, sections, n=1)
    assert list(all_counts.index) == ["b"]  # poet b has 4 records, all verse-less or non-verse

    verse_counts = poet_form_counts(verse_only, sections, n=1)
    assert list(verse_counts.index) == ["a"]
    assert verse_counts.loc["a", NO_SINGLE_FORM] == 1  # poem 2 has no section record
    assert verse_counts.to_numpy().sum() == 2

    shares = forms_by_poet(verse_only, sections, n=1)
    assert shares.sum(axis=1).tolist() == pytest.approx([100.0])


def test_empty_inputs_return_empty_tables_with_expected_columns():
    poems = make_poems([])
    sections = pd.DataFrame({"poem_id": pd.Series(dtype="int64"), "poem_format": pd.Series(dtype=str)})

    table = length_by_form(poems, sections)
    assert list(table.columns) == LENGTH_COLUMNS
    assert table.empty

    assert forms_by_poet(poems, sections).empty


def test_median_lines_are_drawn_above_the_boxes():
    script = ROOT / "pipelines" / "phase-2-exploration" / "04_forms_and_lengths.py"
    spec = importlib.util.spec_from_file_location("forms_and_lengths", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    lengths = pd.DataFrame({"poem_format": ["Ghazal"] * 3, "verse_words": [10, 20, 30]})
    table = pd.DataFrame({"poem_format": ["Ghazal"], "poems": [3]})
    fig = module.plot_lengths(lengths, table)
    ax = fig.axes[0]
    medians = [line for line in ax.lines if list(line.get_ydata()) == [20, 20]]
    assert len(medians) == 1
    assert medians[0].get_zorder() > max(box.get_zorder() for box in ax.patches)
    plt.close(fig)
