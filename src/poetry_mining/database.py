"""Read the audit database, so that no other code needs SQL.

The database stores every ID and order as text. These functions return them as integers, sorted
as numbers.
"""

import sqlite3
from collections.abc import Iterable, Iterator
from contextlib import closing, contextmanager

import pandas as pd

from poetry_mining import paths

# SQLite limits the number of values in one query.
BATCH_SIZE = 10_000

# Everything Python treats as the end of a line.
LINE_BREAKS = "[\n\r\v\f\x1c-\x1e\x85\u2028\u2029]+"

VERSE_COLUMNS = ["poem_id", "verse_order", "position", "couplet_index", "text_raw"]


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    """Open the audit database read-only, and close it afterwards."""
    path = paths.AUDIT_DB
    if not path.is_file():
        raise FileNotFoundError(
            f"The audit database is missing: {path}. "
            "Follow docs/audit-guide.md to download the dataset and run the full audit."
        )
    with closing(sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)) as connection:
        yield connection


def _to_integers(table: pd.DataFrame, optional: Iterable[str] = ()) -> pd.DataFrame:
    """Turn the text IDs and orders of a table into integers. Optional columns may have gaps."""
    for column in table.columns.intersection(["poem_id", "verse_order"]):
        table[column] = table[column].astype("int64")
    for column in table.columns.intersection(list(optional)):
        table[column] = table[column].astype("string").astype("Int64")
    return table


def load_poems(columns: list[str]) -> pd.DataFrame:
    """Return the chosen columns of all poem records, one row per poem, sorted by poem_id.

    The columns are described in docs/data-dictionary.md. The order of rows is the same whichever
    columns are chosen.
    """
    if isinstance(columns, str) or not columns:
        raise ValueError('Give a list of column names, such as ["poem_id", "poet_slug"].')
    with _connect() as connection:
        known = [row[1] for row in connection.execute("PRAGMA table_info(poems)")]
        unknown = [column for column in columns if column not in known]
        if unknown:
            raise ValueError(f"Unknown columns: {', '.join(unknown)}. Use: {', '.join(known)}.")
        poems = pd.read_sql_query(
            f"SELECT {', '.join(columns)} FROM poems ORDER BY CAST(poem_id AS INTEGER)",
            connection,
        )
    return _to_integers(poems, optional=["metre_id"])


def load_whole_sections() -> pd.DataFrame:
    """Return the form, metre and rhyme of every poem with exactly one whole-poem section.

    Poems with several whole-poem sections are left out, because it is unclear which one applies.
    The source has both missing and empty rhyme letters. Both are returned as missing.
    """
    with _connect() as connection:
        sections = pd.read_sql_query(
            """
            SELECT poem_id, poem_format, metre_id, NULLIF(rhyme_letters, '') AS rhyme_letters
            FROM sections
            WHERE section_type = 'WholePoem'
            GROUP BY poem_id
            HAVING COUNT(*) = 1
            ORDER BY CAST(poem_id AS INTEGER)
            """,
            connection,
        )
    return _to_integers(sections, optional=["metre_id"])


def load_verses(poem_ids: Iterable[int]) -> pd.DataFrame:
    """Return the verses (half-lines) of the given poems, sorted by poem_id and reading order.

    A line break inside a verse becomes a space, so that one verse is always one line.
    couplet_index is missing for verses that do not belong to a couplet, such as comments.
    """
    # The index of the table holds text, so the IDs are passed as text.
    wanted = [str(poem_id) for poem_id in sorted({int(poem_id) for poem_id in poem_ids})]
    parts = []
    with _connect() as connection:
        # Runs once even without IDs, which gives an empty table with the right columns.
        for start in range(0, max(len(wanted), 1), BATCH_SIZE):
            batch = wanted[start : start + BATCH_SIZE]
            parts.append(
                pd.read_sql_query(
                    f"SELECT {', '.join(VERSE_COLUMNS)} FROM verses "
                    f"WHERE poem_id IN ({', '.join('?' * len(batch))})",
                    connection,
                    params=batch,
                )
            )
    verses = _to_integers(pd.concat(parts, ignore_index=True), optional=["couplet_index"])
    verses["text_raw"] = verses["text_raw"].str.replace(LINE_BREAKS, " ", regex=True)
    return verses.sort_values(["poem_id", "verse_order"], kind="stable", ignore_index=True)
