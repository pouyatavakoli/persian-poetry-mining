from ganjoor_audit.modules.text import normalize_persian, sha256_text, word_count

def test_persian_normalization():
    assert normalize_persian("كِتاب ي") == "کِتاب ی"
    assert normalize_persian("می\u0640روم") == "میروم"
    assert normalize_persian("  الف   ب ") == "الف ب"
    assert normalize_persian("عَلَم", remove_diacritics=True) == "علم"

def test_word_count_and_hash():
    assert word_count("الف  ب") == 2
    assert sha256_text("test") == sha256_text("test")
