from importlib.resources import files

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import pytest
from matplotlib.figure import Figure

from poetry_mining.text import (
    ALL_TYPING_MEASURES,
    ALPHABET,
    OTHER_SOURCE,
    TYPING_MEASURE_KEYS,
    TYPING_TABLE_COLUMNS,
    chart_group_summary_table,
    chart_groups_for_poets,
    clean_text,
    load_function_words,
    measure_summary_table,
    mi_joined_top_tokens,
    mi_measures,
    mi_remainders,
    plot_typing_habits,
    poet_clean_measures,
    poet_source_breakdown,
    poet_typing_table,
    select_top_measures,
    source_summary_table,
    split_words,
    summary_counts,
    tokenize,
    typing_measures,
)


def test_alphabet_has_33_different_letters():
    assert len(ALPHABET) == len(set(ALPHABET)) == 33
    assert clean_text(ALPHABET) == ALPHABET


@pytest.mark.parametrize(
    ("raw", "cleaned"),
    [
        ("به بویِ نافه‌ای کآخِر صبا زان طُرّه بُگشاید", "به بوی نافه ای کآخر صبا زان طره بگشاید"),
        ("كِتابِ مؤمن،\nخانهٔ يار", "کتاب مومن\nخانه یار"),
    ],
)
def test_examples(raw, cleaned):
    assert clean_text(raw) == cleaned


@pytest.mark.parametrize(
    ("raw", "cleaned"),
    [
        pytest.param("\ufefb", "لا", id="nfkc-ligature"),
        pytest.param("ا\u0653ب", "آب", id="nfkc-alef-with-separate-madda"),
        pytest.param("\u064a\u0649\u0643", "ییک", id="arabic-yeh-and-kaf"),
        pytest.param("گُلِ سَرخّ", "گل سرخ", id="diacritics"),
        pytest.param("رحم\u0670ن", "رحمن", id="superscript-alef"),
        pytest.param("گـــل", "گل", id="tatweel"),
        pytest.param("أإٱ", "ااا", id="alef-forms"),
        pytest.param("ؤ", "و", id="waw-with-hamza"),
        pytest.param("ئ", "ی", id="yeh-with-hamza"),
        pytest.param("ۀة", "هه", id="heh-forms"),
        pytest.param("ماء", "ما", id="hamza-removed"),
        pytest.param("آب", "آب", id="alef-with-madda-kept"),
        pytest.param("می\u200cروم", "می روم", id="zero-width-non-joiner"),
        pytest.param("گ\u200d\u200e\ufeffل", "گل", id="invisible-characters"),
        pytest.param("گل،باغ؟ (۱۲) abc!", "گل باغ", id="other-characters"),
        pytest.param("گل\tباغ\u00a0یار", "گل باغ یار", id="other-spaces"),
        pytest.param("  گل   باغ  \n  یار ", "گل باغ\nیار", id="spaces-in-each-line"),
    ],
)
def test_rules(raw, cleaned):
    assert clean_text(raw) == cleaned


def test_words_are_not_split():
    assert clean_text("میروم") == "میروم"


MESSY = [
    "",
    "\n",
    "گل\n\n  ۱۲۳  \nباغ\n",
    "كِتابِ مؤمن،\nخانهٔ يار",
    "\u200cمی\u200c\u200cروم\u200f\nabc\n\u0651",
    "\ufdf2 \ufc60 ا\u0654",
]


@pytest.mark.parametrize("raw", MESSY)
def test_cleaning_twice_changes_nothing(raw):
    assert clean_text(clean_text(raw)) == clean_text(raw)


@pytest.mark.parametrize("raw", MESSY)
def test_number_of_lines_and_characters(raw):
    cleaned = clean_text(raw)
    assert cleaned.count("\n") == raw.count("\n")
    assert set(cleaned) <= set(ALPHABET + " \n")


def test_tokenize():
    assert tokenize("گل از باغ، آمد") == ["گل", "از", "باغ", "آمد"]
    assert tokenize("می\u200cروم\nگل") == ["می", "روم", "گل"]
    assert tokenize(" ،\n") == []


def test_split_words_keeps_order_and_repeats():
    assert split_words(["گل", "از", "باغ"]) == (["از"], ["گل", "باغ"])
    assert split_words(["که", "گل", "از", "گل", "که"]) == (["که", "از", "که"], ["گل", "گل"])
    assert split_words([]) == ([], [])


def test_function_words_are_clean_and_unique():
    file = files("poetry_mining") / "resources" / "function_words.txt"
    lines = file.read_text(encoding="utf-8").splitlines()
    words = [line for line in lines if line and not line.startswith("#")]
    assert words
    assert len(words) == len(set(words))
    assert [clean_text(word) for word in words] == words
    assert all(tokenize(word) == [word] for word in words)
    assert load_function_words() == set(words)


def test_changing_the_returned_list_does_not_change_the_original():
    load_function_words().clear()
    assert "از" in load_function_words()


def test_typing_measure_keys():
    assert TYPING_MEASURE_KEYS == (
        "zwnj",
        "diacritics",
        "punctuation",
        "yeh_hamza",
        "waw_hamza",
        "alef_hamza",
        "heh_hamza",
    )
    assert tuple(typing_measures("گل")) == TYPING_MEASURE_KEYS


def test_typing_measures_issue_example():
    measures = typing_measures("می\u200cروم، دل")
    assert measures["zwnj"] == 50.0
    assert measures["punctuation"] == 50.0
    for key in TYPING_MEASURE_KEYS:
        if key not in ("zwnj", "punctuation"):
            assert measures[key] == 0.0


@pytest.mark.parametrize("text", ["", " ", "   \n\t  "])
def test_typing_measures_empty_text(text):
    assert typing_measures(text) == dict.fromkeys(TYPING_MEASURE_KEYS, 0.0)


def test_typing_measures_counts_exact_characters_per_100_words():
    # Ten words, so one character per word is exactly 10.0.
    text = " ".join(
        [
            "می\u200cروم",  # one ZWNJ
            "\u200c\u200cگل",  # two ZWNJs at the start of one word
            "س\u064e\u064b\u065f\u0670\u0640",  # four diacritics; tatweel (U+0640) is not one
            "گل،دل،؛",  # two Arabic commas and one semicolon (Po)
            "«گل»",  # opening and closing guillemets (Pi, Pf)
            "گل_دار.",  # underscore (Pc) and full stop (Po)
            "گل+دل$",  # plus (Sm) and dollar (Sc) are symbols, not punctuation
            "مؤمنئ",  # waw with hamza and yeh with hamza
            "أخۀئ",  # alef with hamza, heh with hamza, yeh with hamza
            "يإءة",  # lookalikes that must not be counted: ي إ ء ة
        ]
    )
    assert len(text.split()) == 10
    assert typing_measures(text) == {
        "zwnj": 30.0,
        "diacritics": 40.0,
        "punctuation": 70.0,
        "yeh_hamza": 20.0,
        "waw_hamza": 10.0,
        "alef_hamza": 10.0,
        "heh_hamza": 10.0,
    }


def test_typing_measures_splits_words_on_any_whitespace():
    measures = typing_measures("ئ\tب\nج\u064b")
    assert measures["yeh_hamza"] == pytest.approx(100.0 / 3)
    assert measures["diacritics"] == pytest.approx(100.0 / 3)
    assert measures["zwnj"] == 0.0


def test_clean_text_removes_all_typing_marks():
    raw = "گُل، ئ رؤیا أرد ۀ می\u200cروم"
    assert all(value > 0 for value in typing_measures(raw).values())
    assert typing_measures(clean_text(raw)) == dict.fromkeys(TYPING_MEASURE_KEYS, 0.0)


def test_mi_remainders_only_from_words_after_a_separate_mi():
    assert mi_remainders(["می روم و می شود", "میروم", "می"]) == {"روم", "شود"}
    assert mi_remainders(["میروم", "می آمد"]) == {"آمد"}
    assert mi_remainders([]) == set()


def test_mi_remainders_do_not_cross_poem_boundaries():
    assert mi_remainders(["آخر می", "اول"]) == set()


def test_mi_measures_counts_separate_and_attested_joined():
    text = "می روم میروم میرفت می شود میان می"  # eight words
    measures = mi_measures(text, {"روم", "شود"})
    assert measures == {"mi_separate": 37.5, "mi_joined": 12.5}


def test_mi_measures_never_counts_mi_itself_as_joined():
    assert mi_measures("می", {""}) == {"mi_separate": 100.0, "mi_joined": 0.0}


@pytest.mark.parametrize("text", ["", " \n "])
def test_mi_measures_empty_text(text):
    assert mi_measures(text, {"روم"}) == {"mi_separate": 0.0, "mi_joined": 0.0}


def test_mi_measures_uses_remainders_from_other_poems():
    texts = ["می روم", "میروم میرفت"]
    remainders = mi_remainders(texts)
    assert remainders == {"روم"}
    assert mi_measures(texts[1], remainders) == {"mi_separate": 0.0, "mi_joined": 50.0}


# --- per-poet tables, source grouping and chart ----------------------------------------


def make_candidates() -> pd.DataFrame:
    """Tiny made-up candidate table with four poets, four sources and clean text."""
    rows = [
        # p1: two poems from source A and one from B -> main source A (66.67% of poems).
        ("p1", "A", "می\u200cروم،", "می روم"),
        ("p1", "A", "می\u200cروم", "می روم"),
        ("p1", "B", "میروم", "میروم"),
        # p2: single source B.
        ("p2", "B", "میروم می شود", "میروم می شود"),
        # p3: single source C (C has only this one poet -> Other on the chart).
        ("p3", "C", "ئ گُل", "ی گل"),
        # p4: uses source B only as a minority source (its main source D has two poets).
        ("p4", "D", "گل، دل", "گل دل"),
        ("p4", "D", "أمیر", "امیر"),
        ("p4", "B", "گل", "گل"),
    ]
    return pd.DataFrame(rows, columns=["poet_slug", "source_name", "text_raw", "text_clean"])


def test_poet_typing_table_columns_and_per_100_words_over_poet_words():
    table = poet_typing_table(make_candidates())
    assert list(table.columns) == TYPING_TABLE_COLUMNS
    assert list(table["poet_slug"]) == ["p1", "p2", "p3", "p4"]
    assert list(table["source_name"]) == ["A", "B", "C", "D"]

    p1 = table.set_index("poet_slug").loc["p1"]
    # p1 has 3 raw words: "می\u200cروم،", "می\u200cروم", "میروم" -> 2 ZWNJs and 1 comma.
    assert p1["zwnj"] == pytest.approx(200.0 / 3)
    assert p1["punctuation"] == pytest.approx(100.0 / 3)
    # p1 clean words: "می روم", "می روم", "میروم" -> 5 words, 2 separate می and 1 joined میروم.
    # remainders across all clean texts contain "روم" (from "می روم").
    assert p1["mi_separate"] == pytest.approx(40.0)
    assert p1["mi_joined"] == pytest.approx(20.0)

    p3 = table.set_index("poet_slug").loc["p3"]
    assert p3["diacritics"] == pytest.approx(50.0)  # one damma in "گُل" over two words
    assert p3["yeh_hamza"] == pytest.approx(50.0)


def test_poet_typing_table_weights_poet_words_not_mean_of_poem_rates():
    # Poem 1 has 1 word with 1 ZWNJ (100 per 100 words), poem 2 has 9 words with none.
    df = pd.DataFrame(
        [
            ("p1", "S", "می\u200cروم", "می روم"),
            ("p1", "S", "ب س ش ص ض ط ظ ع غ", "ب س ش ص ض ط ظ ع غ"),
        ],
        columns=["poet_slug", "source_name", "text_raw", "text_clean"],
    )
    table = poet_typing_table(df)
    # 1 ZWNJ over 10 words = 10.0, whereas the mean of poem rates would be 50.0.
    assert table.loc[0, "zwnj"] == pytest.approx(10.0)


def test_poet_typing_table_mode_tie_breaks_alphabetically():
    df = pd.DataFrame(
        [
            ("p1", "Z-source", "گل", "گل"),
            ("p1", "A-source", "گل", "گل"),
        ],
        columns=["poet_slug", "source_name", "text_raw", "text_clean"],
    )
    assert poet_typing_table(df).loc[0, "source_name"] == "A-source"


def test_poet_clean_measures_are_all_zero_on_clean_text():
    df = pd.DataFrame(
        [("p1", "A", "گُل، ئ رؤیا أرد ۀ می\u200cروم", clean_text("گُل، ئ رؤیا أرد ۀ می\u200cروم"))],
        columns=["poet_slug", "source_name", "text_raw", "text_clean"],
    )
    clean_table = poet_clean_measures(df)
    assert list(clean_table.columns) == ["poet_slug", *TYPING_MEASURE_KEYS]
    assert clean_table.loc[0, list(TYPING_MEASURE_KEYS)].tolist() == [0.0] * 7


def test_select_top_measures_picks_largest_std_and_validates_n():
    # Build two measure columns with different spread.
    rows = []
    for i, poet in enumerate(["p1", "p2", "p3", "p4"]):
        row = dict.fromkeys(TYPING_TABLE_COLUMNS, 0.0)
        row["poet_slug"] = poet
        row["source_name"] = "S"
        row["zwnj"] = float(i)  # small spread
        row["diacritics"] = float(i * 10)  # largest spread
        row["punctuation"] = float(i * 5)  # second largest spread
        rows.append(row)
    table = pd.DataFrame(rows, columns=TYPING_TABLE_COLUMNS)
    assert select_top_measures(table, n=3) == ["diacritics", "punctuation", "zwnj"]
    assert select_top_measures(table, n=2) == ["diacritics", "punctuation"]
    with pytest.raises(ValueError):
        select_top_measures(table, n=0)


def test_measure_summary_table_reports_clean_values_and_zero_counts():
    df = make_candidates()
    table = poet_typing_table(df)
    clean_table = poet_clean_measures(df)
    summary = measure_summary_table(table, clean_table, ["zwnj"]).set_index("measure")
    assert summary.loc["zwnj", "measured_on"] == "text_raw"
    assert summary.loc["zwnj", "clean_mean"] == 0.0
    assert summary.loc["zwnj", "clean_max"] == 0.0
    assert summary.loc["zwnj", "selected"] == bool(True)
    assert not summary.loc["mi_separate", "selected"]
    assert summary.loc["mi_separate", "measured_on"] == "text_clean"
    assert summary.loc["mi_separate", "clean_mean"] == pytest.approx(
        summary.loc["mi_separate", "mean"]
    )
    assert summary.loc["waw_hamza", "poets_with_zero"] == 4  # nobody typed ؤ
    assert summary["std_rank"].min() == 1 and summary["std_rank"].max() == 9


def test_chart_groups_group_sources_with_one_poet_as_other():
    df = make_candidates()
    table = poet_typing_table(df)
    groups = chart_groups_for_poets(df, table)
    # A appears only in p1's ghazals, C only in p3's and D only in p4's -> all Other.
    # B appears in p1, p2 and p4 -> stays B for p2 (its most frequent source).
    assert groups["p1"] == OTHER_SOURCE
    assert groups["p2"] == "B"
    assert groups["p3"] == OTHER_SOURCE
    assert groups["p4"] == OTHER_SOURCE


def test_chart_groups_keep_source_used_by_multiple_poets_even_if_main_for_one():
    df = pd.DataFrame(
        [
            ("p1", "OnlyP1", "گل", "گل"),
            ("p1", "OnlyP1", "گل", "گل"),
            ("p1", "Shared", "گل", "گل"),
            ("p2", "Shared", "گل", "گل"),  # Shared is main of p2 and minority of p1
        ],
        columns=["poet_slug", "source_name", "text_raw", "text_clean"],
    )
    table = poet_typing_table(df)
    groups = chart_groups_for_poets(df, table)
    assert groups["p1"] == OTHER_SOURCE  # OnlyP1 has just one poet (p1)
    assert groups["p2"] == "Shared"  # Shared has two poets (p1, p2), not Other


def test_source_summary_and_poet_source_breakdown_counts():
    df = make_candidates()
    table = poet_typing_table(df)
    sources = source_summary_table(df, table).set_index("source_name")
    assert set(sources.index) == {"A", "B", "C", "D"}
    assert sources.loc["A", "poets"] == 1
    assert sources.loc["A", "ghazals"] == 2
    assert sources.loc["A", "chart_group"] == OTHER_SOURCE
    assert sources.loc["B", "poets"] == 3  # p1, p2, p4 all use B
    assert sources.loc["B", "ghazals"] == 3
    assert sources.loc["B", "main_source_poets"] == 1  # only p2 has B as most frequent
    assert sources.loc["B", "chart_group"] == "B"

    breakdown = poet_source_breakdown(df)
    p1_rows = breakdown[breakdown["poet_slug"] == "p1"]
    assert p1_rows["source_name"].tolist() == ["A", "B"]
    assert p1_rows["ghazals"].tolist() == [2, 1]
    assert p1_rows["percent_of_poet"].tolist() == pytest.approx([200.0 / 3, 100.0 / 3])


def test_summary_counts_and_mi_joined_top_tokens():
    df = make_candidates()
    table = poet_typing_table(df)
    groups = chart_groups_for_poets(df, table)
    summary_frame = summary_counts(df, table, groups)
    summary = dict(zip(summary_frame["measure"], summary_frame["value"]))
    assert summary["ghazals"] == "8"
    assert summary["poets"] == "4"
    assert summary["sources"] == "4"
    assert summary["poets_with_one_source"] == "2"  # only p2 and p3 have one source
    assert summary["sources_with_one_poet"] == "3"  # A, C, D have one poet each (B has three)

    tokens = mi_joined_top_tokens(df, n=5)
    # Clean texts have میروم once in p1 and once in p2 ("میروم می شود").
    # میرفت does not appear; "شود" appears after می in p2 so no other joined token exists.
    assert tokens.loc[0, "token"] == "میروم"
    assert tokens.loc[0, "count"] == 2
    assert tokens.loc[0, "percent_of_joined"] == pytest.approx(100.0)


def test_chart_group_summary_table_means_and_counts():
    df = make_candidates()
    table = poet_typing_table(df)
    groups = chart_groups_for_poets(df, table)
    gsum = chart_group_summary_table(table, groups)
    assert set(gsum["chart_group"]) == {"B", OTHER_SOURCE}
    other_row = gsum[gsum["chart_group"] == OTHER_SOURCE].iloc[0]
    assert other_row["poets"] == 3
    assert other_row["chart_label"] == OTHER_SOURCE
    assert set(f"{m}_mean" for m in ALL_TYPING_MEASURES) <= set(gsum.columns)


def test_plot_typing_habits_builds_figure_with_labels_and_caption():
    df = make_candidates()
    table = poet_typing_table(df)
    clean_table = poet_clean_measures(df)
    groups = chart_groups_for_poets(df, table)
    selected = select_top_measures(table, n=3)
    measures_table = measure_summary_table(table, clean_table, selected)

    fig = plot_typing_habits(
        table, groups, selected, measures_table, ghazals_total=len(df)
    )
    try:
        assert isinstance(fig, Figure)
        assert len(fig.axes) == 3
        for ax in fig.axes:
            assert ax.get_title()
            assert ax.get_xlabel()
        assert fig._suptitle is not None and fig._suptitle.get_text()
        all_text = "\n".join(t.get_text() for t in fig.texts)
        assert "What is counted:" in all_text
        # No figure-level text, axis label or legend overlaps another.
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        texts = [t for t in fig.texts if t.get_text()]
        titles_and_labels = [
            artist
            for ax in fig.axes
            for artist in (ax.title, ax.xaxis.label)
            if artist.get_text()
        ]
        boxes = [t.get_window_extent(renderer) for t in texts + titles_and_labels]
        for i, box1 in enumerate(boxes):
            for box2 in boxes[i + 1 :]:
                assert not box1.overlaps(box2)
        legend_box = fig.legends[0].get_window_extent(renderer)
        for box in boxes:
            assert not legend_box.overlaps(box)
    finally:
        plt.close(fig)
