from __future__ import annotations
import csv
import json
from pathlib import Path

def run_quality_checks(conn, output_dir: Path):
    poem_n = conn.execute("SELECT COUNT(*) FROM poems").fetchone()[0]
    verse_n = conn.execute("SELECT COUNT(*) FROM verses").fetchone()[0]
    checks = []
    def add(name, count, denominator, severity, interpretation):
        pct = round(100 * count / denominator, 4) if denominator else 0.0
        checks.append({"check": name, "affected_records": int(count),
            "records_examined": int(denominator), "affected_pct": pct,
            "severity": severity, "interpretation": interpretation})
    if poem_n:
        queries = [
            ("Empty poem text", "SELECT COUNT(*) FROM poems WHERE has_text=0", "high", "Poem has no usable verse text."),
            ("Missing or blank title", "SELECT COUNT(*) FROM poems WHERE has_title=0", "medium", "Title absent or blank."),
            ("Single-verse poems", "SELECT COUNT(*) FROM poems WHERE verse_count=1", "review", "Inspect form; not automatically invalid."),
            ("Odd verse count", "SELECT COUNT(*) FROM poems WHERE verse_count % 2=1", "review", "Some poetic forms are not conventional couplets."),
            ("No poem-level metre", "SELECT COUNT(*) FROM poems WHERE metre_level<>'poem'", "informational", "Not a gap by itself: metre may be recorded on a section."),
            ("No metre at any level", "SELECT COUNT(*) FROM poems WHERE metre_level='none'", "informational", "No metre on the poem or its sections, including prose."),
            ("No metre at any level, excluding prose", "SELECT COUNT(*) FROM poems WHERE metre_level='none' AND text_kind IN ('verse','mixed')", "review", "Contains verse, so a metre could apply."),
            ("No poem-level rhyme letters", "SELECT COUNT(*) FROM poems WHERE rhyme_level<>'poem'", "informational", "Not a gap by itself: rhyme may be recorded on a section."),
            ("No rhyme letters at any level", "SELECT COUNT(*) FROM poems WHERE rhyme_level='none'", "informational", "No rhyme letters on the poem or its sections, including prose."),
            ("Contains prose", "SELECT COUNT(*) FROM poems WHERE prose_words>0", "review", "Separate prose from verse before modelling."),
            ("Has a non-Persian language tag", "SELECT COUNT(*) FROM poems WHERE REPLACE(COALESCE(language_tags,''),'fa-IR','') NOT IN ('',',')", "review", "Tags are sparse; an untagged poem is only presumed Persian."),
            ("Duplicate poem IDs", "SELECT COALESCE(SUM(n),0) FROM (SELECT COUNT(*) AS n FROM poems GROUP BY poem_id HAVING COUNT(*)>1)", "high", "Repeated identifiers; inspect source records."),
            ("Duplicate normalized poem text", "SELECT COALESCE(SUM(n),0) FROM (SELECT COUNT(*) AS n FROM poems GROUP BY text_sha256 HAVING COUNT(*)>1)", "review", "Exact normalized duplicates; variants may be legitimate.")
        ]
        for name, sql, severity, note in queries:
            add(name, conn.execute(sql).fetchone()[0], poem_n, severity, note)
    if verse_n:
        queries = [
            ("Empty verses", "SELECT COUNT(*) FROM verses WHERE is_empty=1", "high", "Verse record contains no text."),
            ("Missing verse order", "SELECT COUNT(*) FROM verses WHERE verse_order IS NULL OR TRIM(verse_order)=''", "medium", "VOrder is missing."),
            ("Duplicate (poem_id, verse_order)", """SELECT COALESCE(SUM(n),0) FROM
                (SELECT COUNT(*) AS n FROM verses GROUP BY poem_id, verse_order HAVING COUNT(*)>1)""",
             "high", "Potentially ambiguous verse ordering.")
        ]
        for name, sql, severity, note in queries:
            add(name, conn.execute(sql).fetchone()[0], verse_n, severity, note)
    duplicate_rows = conn.execute("""SELECT poem_id, poet, title, full_url, text_sha256, relative_path
        FROM poems WHERE text_sha256 IN
        (SELECT text_sha256 FROM poems GROUP BY text_sha256 HAVING COUNT(*)>1)
        ORDER BY text_sha256, poet""")
    dup_path = output_dir / "tables" / "duplicate_poems.csv"
    with dup_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(["poem_id","poet","title","full_url","text_sha256","relative_path"])
        writer.writerows(duplicate_rows)
    with (output_dir / "quality_checks.json").open("w", encoding="utf-8") as handle:
        json.dump(checks, handle, ensure_ascii=False, indent=2)
    with (output_dir / "tables" / "quality_checks.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "check", "affected_records", "records_examined", "affected_pct", "severity", "interpretation"
        ])
        writer.writeheader()
        writer.writerows(checks)
    return checks

def _median(conn, column, where):
    n = conn.execute(f"SELECT COUNT(*) FROM poems WHERE {where}").fetchone()[0]
    return conn.execute(f"SELECT {column} FROM poems WHERE {where} ORDER BY {column} LIMIT 1 OFFSET ?",
                        ((n - 1) // 2,)).fetchone()[0]

def profile_text(conn, output_dir: Path):
    """Describe verse, prose and language tags separately, so totals do not mix them."""
    kinds = []
    for kind, poems, verse, prose, comment, longest in conn.execute("""SELECT text_kind, COUNT(*),
            SUM(verse_words), SUM(prose_words), SUM(comment_words), MAX(word_count_whitespace)
            FROM poems GROUP BY text_kind ORDER BY COUNT(*) DESC""").fetchall():
        kinds.append({"text_kind": kind, "poems": poems, "verse_words": verse, "prose_words": prose,
            "comment_words": comment, "max_words": longest,
            "median_words": _median(conn, "word_count_whitespace", f"text_kind='{kind}'")})
    languages = [{"language_tags": tags or "(untagged)", "poems": n} for tags, n in conn.execute(
        "SELECT language_tags, COUNT(*) FROM poems GROUP BY 1 ORDER BY 2 DESC")]
    levels = [{"field": field, "level": level, "poems": n}
              for field in ("metre", "rhyme") for level, n in conn.execute(
        f"SELECT {field}_level, COUNT(*) FROM poems GROUP BY 1 ORDER BY 2 DESC")]
    profile = {"text_kinds": kinds, "languages": languages, "metadata_levels": levels}
    for name, rows in profile.items():
        with (output_dir / "tables" / f"{name}.csv").open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else [])
            writer.writeheader()
            writer.writerows(rows)
    return profile

def check_references(conn):
    checks = []
    specs = [("poem_tags", "person_id", "people.json"),
             ("poem_tags", "location_id", "locations.json"),
             ("literary_tags", "device_id", "literary-devices.json")]
    for table, column, refname in specs:
        total = conn.execute(f"SELECT COUNT(*) FROM {table} WHERE {column} IS NOT NULL").fetchone()[0]
        available = conn.execute("SELECT COUNT(*) FROM references_ids WHERE reference_name=?", (refname,)).fetchone()[0]
        if not total:
            continue
        if not available:
            unresolved, checkable = None, False
        else:
            unresolved = conn.execute(f"""SELECT COUNT(*) FROM {table} t
                LEFT JOIN references_ids r ON r.reference_name=? AND r.ref_id=t.{column}
                WHERE t.{column} IS NOT NULL AND r.ref_id IS NULL""", (refname,)).fetchone()[0]
            checkable = True
        checks.append({"reference": column, "reference_file": refname, "non_null_references": total,
            "unresolved_references": unresolved, "checkable": checkable})
    return checks
