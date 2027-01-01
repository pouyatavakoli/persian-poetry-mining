"""Turn raw verse text into comparable text.

This is stricter than poetry_mining.audit.text, which keeps punctuation and spelling as they are.
"""

import re
import unicodedata
from collections import Counter
from functools import cache
from importlib.resources import files

ALPHABET = "آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی"

ZERO_WIDTH_NON_JOINER = "\u200c"

# Letters typed in more than one way, with the form that is kept.
SAME_LETTER = str.maketrans(
    {
        "ي": "ی",
        "ى": "ی",
        "ك": "ک",
        "أ": "ا",
        "إ": "ا",
        "ٱ": "ا",
        "ؤ": "و",
        "ئ": "ی",
        "ۀ": "ه",
        "ة": "ه",
        "ء": None,
    }
)

DIACRITICS_AND_TATWEEL = re.compile("[\u064b-\u065f\u0670\u0640]")
NOT_A_LETTER = re.compile(f"[^{ALPHABET}\n]")
SPACES = re.compile(" +")


def clean_text(text: str) -> str:
    """Return only the 33 Persian letters, single spaces and the original line breaks (\\n).

    Different spellings of a letter, diacritics, punctuation, digits and invisible characters are
    evened out, so that a line looks the same whoever typed it. Cleaning twice changes nothing.

    Words are never joined or split by meaning: "میروم" typed as one word still differs from
    "می روم", which is also what "می\\u200cروم" becomes.
    """
    text = unicodedata.normalize("NFKC", text)
    text = DIACRITICS_AND_TATWEEL.sub("", text)
    text = text.translate(SAME_LETTER)
    text = text.replace(ZERO_WIDTH_NON_JOINER, " ")
    text = "".join(character for character in text if unicodedata.category(character) != "Cf")
    text = NOT_A_LETTER.sub(" ", text)
    return "\n".join(SPACES.sub(" ", line).strip() for line in text.split("\n"))


def tokenize(text: str) -> list[str]:
    """Clean the text, then split it into words."""
    return clean_text(text).split()


@cache
def _function_words() -> frozenset[str]:
    file = files("poetry_mining") / "resources" / "function_words.txt"
    lines = (line.strip() for line in file.read_text(encoding="utf-8").splitlines())
    return frozenset(line for line in lines if line and not line.startswith("#"))


def load_function_words() -> set[str]:
    """Return the project's list of grammatical words, from resources/function_words.txt."""
    return set(_function_words())


def split_words(tokens: list[str]) -> tuple[list[str], list[str]]:
    """Separate function words from content words, each in their original order."""
    function_words = _function_words()
    return (
        [token for token in tokens if token in function_words],
        [token for token in tokens if token not in function_words],
    )


TYPING_MEASURE_KEYS = (
    "zwnj",
    "diacritics",
    "punctuation",
    "yeh_hamza",
    "waw_hamza",
    "alef_hamza",
    "heh_hamza",
)


def typing_measures(text: str) -> dict[str, float]:
    """Return typing marks per 100 whitespace-separated words (text.split()).

    Counts zero-width non-joiners (U+200C), diacritics (U+064B to U+065F and U+0670),
    punctuation (Unicode categories starting with "P"), and each of ئ, ؤ, أ and ۀ.
    Text with no words returns 0.0 for every key.
    """
    words = len(text.split())
    if not words:
        return dict.fromkeys(TYPING_MEASURE_KEYS, 0.0)
    counts = Counter(text)
    marks = {
        "zwnj": counts[ZERO_WIDTH_NON_JOINER],
        "diacritics": sum(
            n for ch, n in counts.items() if "\u064b" <= ch <= "\u065f" or ch == "\u0670"
        ),
        "punctuation": sum(
            n for ch, n in counts.items() if unicodedata.category(ch).startswith("P")
        ),
        "yeh_hamza": counts["ئ"],
        "waw_hamza": counts["ؤ"],
        "alef_hamza": counts["أ"],
        "heh_hamza": counts["ۀ"],
    }
    return {key: marks[key] * 100.0 / words for key in TYPING_MEASURE_KEYS}
