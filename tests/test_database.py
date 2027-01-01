import sqlite3
from contextlib import closing

import pandas as pd
import pytest

from poetry_mining import database, paths


@pytest.fixture
def audit_db(tmp_path, monkeypatch):
    """A tiny audit database. IDs and orders are text, as in the real one."""
    path = tmp_path / "with space" / "audit.sqlite3"
    path.parent.mkdir()
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.executescript(
            """
            CREATE TABLE poems (poem_id TEXT, poet_slug TEXT, metre_id TEXT, verse_words INTEGER);
            CREATE TABLE sections (
                poem_id TEXT, section_type TEXT, poem_format TEXT, metre_id TEXT, rhyme_letters TEXT
            );
            CREATE TABLE verses (
                poem_id TEXT, verse_order TEXT, position TEXT, couplet_index TEXT, text_raw TEXT
            );
            """
        )
        connection.executemany(
            "INSERT INTO poems VALUES (?, ?, ?, ?)",
            [("10", "saadi", None, 12), ("9", "hafez", "3", 8)],
        )
        connection.executemany(
            "INSERT INTO sections VALUES (?, ?, ?, ?, ?)",
            [
                ("10", "WholePoem", "Ghazal", None, "ار"),
                ("9", "WholePoem", "Ghazal", "3", "ان"),
                ("9", "Couplet", None, "3", "ان"),
                ("7", "WholePoem", "Ghazal", "3", "ان"),
                ("7", "WholePoem", "Ghazal", "4", "ان"),
                ("6", "Couplet", None, "4", "ان"),
                ("11", "WholePoem", "Masnavi", "4", ""),
                ("12", "WholePoem", "Masnavi", "4", None),
            ],
        )
        connection.executemany(
            "INSERT INTO verses VALUES (?, ?, ?, ?, ?)",
            [("10", "1", "Comment", None, "یادداشت")]
            + [
                ("9", str(order), "Right", str(order // 2), f"مصرع {order}")
                for order in (1, 10, 2, 9)
            ]
            + [("8", "1", "Right", "0", "گل\nباغ"), ("8", "2", "Left", "0", "گل\r\nباغ")],
        )
    monkeypatch.setattr(paths, "AUDIT_DB", path)


def test_load_poems_returns_the_chosen_columns_in_order_of_id(audit_db):
    poems = database.load_poems(["poem_id", "poet_slug", "metre_id"])
    assert list(poems.columns) == ["poem_id", "poet_slug", "metre_id"]
    assert poems["poem_id"].tolist() == [9, 10]
    assert poems["poem_id"].dtype == "int64"
    assert poems["metre_id"].dtype == "Int64"
    assert poems["metre_id"][0] == 3
    assert pd.isna(poems["metre_id"][1])


def test_load_poems_works_without_the_id(audit_db):
    assert database.load_poems(["verse_words"])["verse_words"].tolist() == [8, 12]


@pytest.mark.parametrize("columns", [["poem_id", "wrong"], [], "poem_id"])
def test_load_poems_rejects_wrong_columns(audit_db, columns):
    with pytest.raises(ValueError):
        database.load_poems(columns)


def test_load_whole_sections_keeps_poems_with_exactly_one(audit_db):
    sections = database.load_whole_sections()
    assert list(sections.columns) == ["poem_id", "poem_format", "metre_id", "rhyme_letters"]
    assert sections["poem_id"].tolist() == [9, 10, 11, 12]
    assert sections["metre_id"].dtype == "Int64"


def test_load_whole_sections_returns_empty_rhyme_letters_as_missing(audit_db):
    sections = database.load_whole_sections().set_index("poem_id")
    assert sections["rhyme_letters"].isna().to_dict() == {9: False, 10: False, 11: True, 12: True}


def test_load_verses_sorts_by_number(audit_db):
    verses = database.load_verses([10, 9])
    assert list(verses.columns) == database.VERSE_COLUMNS
    assert verses["poem_id"].tolist() == [9, 9, 9, 9, 10]
    assert verses["verse_order"].tolist() == [1, 2, 9, 10, 1]
    assert verses["couplet_index"].dtype == "Int64"
    assert pd.isna(verses["couplet_index"].iloc[-1])


def test_load_verses_replaces_line_breaks(audit_db):
    assert database.load_verses([8])["text_raw"].tolist() == ["گل باغ", "گل باغ"]


def test_load_verses_reads_every_batch_once(audit_db, monkeypatch):
    monkeypatch.setattr(database, "BATCH_SIZE", 1)
    verses = database.load_verses(pd.Series([8, 9, 10, 9]))
    assert verses["poem_id"].value_counts().to_dict() == {9: 4, 8: 2, 10: 1}


def test_load_verses_without_ids(audit_db):
    verses = database.load_verses([])
    assert verses.empty
    assert list(verses.columns) == database.VERSE_COLUMNS


def test_missing_database_explains_what_to_do(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "AUDIT_DB", tmp_path / "missing.sqlite3")
    with pytest.raises(FileNotFoundError, match="docs/audit-guide.md"):
        database.load_poems(["poem_id"])
    assert not (tmp_path / "missing.sqlite3").exists()
