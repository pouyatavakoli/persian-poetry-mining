"""Turn raw verse text into comparable text.

This is stricter than poetry_mining.audit.text, which keeps punctuation and spelling as they are.
"""

import re
import unicodedata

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
