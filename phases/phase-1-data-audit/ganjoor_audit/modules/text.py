from __future__ import annotations
import hashlib
import re
import unicodedata

ARABIC_TO_PERSIAN = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ۀ": "هٔ"})
DIACRITICS = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")
WHITESPACE = re.compile(r"\s+")
# Letters only: excludes punctuation, digits, diacritics and tatweel.
PERSIAN_LETTERS = re.compile(r"[\u0620-\u063F\u0641-\u064A\u066E\u066F\u0671-\u06D3\u06D5\u06EE\u06EF\u06FA-\u06FC\u06FF]")
DIGITS = re.compile(r"[0-9۰-۹٠-٩]")

def normalize_persian(value, remove_diacritics: bool = False) -> str:
    """Conservative normalization. Punctuation and ZWNJ are preserved."""
    if value is None:
        return ""
    text = unicodedata.normalize("NFC", str(value))
    text = text.translate(ARABIC_TO_PERSIAN).replace("\u0640", "")
    text = WHITESPACE.sub(" ", text).strip()
    if remove_diacritics:
        text = DIACRITICS.sub("", text)
    return text

def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def word_count(value: str) -> int:
    normalized = normalize_persian(value)
    return len(normalized.split()) if normalized else 0

def json_value(value):
    """Serialize nested optional source fields safely for flat exports."""
    import json
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
