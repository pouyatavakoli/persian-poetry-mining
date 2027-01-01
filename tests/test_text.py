from importlib.resources import files

import pytest

from poetry_mining.text import (
    ALPHABET,
    TYPING_MEASURE_KEYS,
    clean_text,
    load_function_words,
    split_words,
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
