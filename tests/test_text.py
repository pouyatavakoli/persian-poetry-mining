import pytest

from poetry_mining.text import ALPHABET, clean_text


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
