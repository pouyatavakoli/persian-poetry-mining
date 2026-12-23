from __future__ import annotations
import csv
import json
import sqlite3
from pathlib import Path

SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
PRAGMA temp_store=FILE;
PRAGMA cache_size=-12000;
CREATE TABLE poems (
 poem_id TEXT, category_id TEXT, poet_id TEXT, poet TEXT, poet_slug TEXT,
 title TEXT, full_title TEXT, full_url TEXT, source_name TEXT, metre_id TEXT, metre TEXT,
 rhyme_letters TEXT, metre_level TEXT, rhyme_level TEXT, language TEXT, language_tags TEXT,
 text_kind TEXT, verse_words INTEGER, prose_words INTEGER, comment_words INTEGER, verse_count INTEGER, couplet_count_observed INTEGER, section_count INTEGER,
 literary_tag_count INTEGER, other_tag_count INTEGER, char_count INTEGER, word_count_whitespace INTEGER,
 persian_char_count INTEGER, digit_count INTEGER, has_text INTEGER, has_title INTEGER,
 text_sha256 TEXT, relative_path TEXT, text_raw TEXT, text_normalized TEXT, text_model TEXT, summary TEXT
);
CREATE INDEX idx_poems_hash ON poems(text_sha256);
CREATE INDEX idx_poems_poet ON poems(poet);
CREATE TABLE verses (
 poem_id TEXT, poet TEXT, poet_id TEXT, verse_order TEXT, position TEXT, couplet_index TEXT,
 section_index TEXT, text_raw TEXT, text_normalized TEXT, text_model TEXT, char_count INTEGER,
 word_count INTEGER, has_summary INTEGER, is_empty INTEGER
);
CREATE INDEX idx_verses_poem_order ON verses(poem_id, verse_order);
CREATE TABLE sections (
 poem_id TEXT, poet TEXT, section_index TEXT, section_type TEXT, verse_type TEXT, poem_format TEXT,
 rhyme_letters TEXT, language TEXT, couplets_count_declared TEXT, metre_id TEXT, plain_text_chars INTEGER
);
CREATE TABLE literary_tags (
 poem_id TEXT, poet TEXT, device_id TEXT, couplet_index TEXT, uncertain TEXT, origin TEXT,
 machine_generated TEXT, parts_count INTEGER
);
CREATE TABLE poem_tags (
 poem_id TEXT, poet TEXT, couplet_index TEXT, person_id TEXT, location_id TEXT, date TEXT, machine_generated TEXT
);
CREATE TABLE references_ids (reference_name TEXT, ref_id TEXT, PRIMARY KEY(reference_name, ref_id));
"""

TABLE_COLUMNS = {
 "poems": ["poem_id","category_id","poet_id","poet","poet_slug","title","full_title","full_url","source_name",
 "metre_id","metre","rhyme_letters","metre_level","rhyme_level","language","language_tags",
 "text_kind","verse_words","prose_words","comment_words","verse_count","couplet_count_observed","section_count","literary_tag_count",
 "other_tag_count","char_count","word_count_whitespace","persian_char_count","digit_count","has_text","has_title",
 "text_sha256","relative_path","text_raw","text_normalized","text_model","summary"],
 "verses": ["poem_id","poet","poet_id","verse_order","position","couplet_index","section_index","text_raw",
 "text_normalized","text_model","char_count","word_count","has_summary","is_empty"],
 "sections": ["poem_id","poet","section_index","section_type","verse_type","poem_format","rhyme_letters","language",
 "couplets_count_declared","metre_id","plain_text_chars"],
 "literary_tags": ["poem_id","poet","device_id","couplet_index","uncertain","origin","machine_generated","parts_count"],
 "poem_tags": ["poem_id","poet","couplet_index","person_id","location_id","date","machine_generated"]
}

def connect_db(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn

def insert_rows(conn, table: str, rows):
    if not rows:
        return
    columns = TABLE_COLUMNS[table]
    placeholders = ",".join("?" for _ in columns)
    sql = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})"
    values = []
    for row in rows:
        values.append(tuple(row.get(col) for col in columns))
    conn.executemany(sql, values)

def export_table_csv(conn: sqlite3.Connection, table: str, target: Path, batch_size: int = 2000):
    columns = TABLE_COLUMNS[table]
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        cursor = conn.execute(f"SELECT {','.join(columns)} FROM {table}")
        while True:
            batch = cursor.fetchmany(batch_size)
            if not batch:
                break
            writer.writerows(batch)

def export_table_jsonl(conn: sqlite3.Connection, table: str, target: Path, batch_size: int = 1000):
    columns = TABLE_COLUMNS[table]
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as handle:
        cursor = conn.execute(f"SELECT {','.join(columns)} FROM {table}")
        while True:
            batch = cursor.fetchmany(batch_size)
            if not batch:
                break
            for row in batch:
                handle.write(json.dumps(dict(zip(columns, row)), ensure_ascii=False, default=str) + "\n")

def reference_ids(conn, name: str):
    return {row[0] for row in conn.execute(
        "SELECT ref_id FROM references_ids WHERE reference_name=?", (name,)
    )}
