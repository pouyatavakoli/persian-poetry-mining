import csv
import json
import subprocess

from ganjoor_audit.modules.extract import classify_text, extract_poem, value_level
from ganjoor_audit.modules.provenance import dataset_version
from ganjoor_audit.modules.settings import RunConfig
from ganjoor_audit.modules.text import PERSIAN_LETTERS
from ganjoor_audit.pipeline import run_audit


def verse(order, position, text):
    return {"VOrder": order, "Position": position, "Text": text, "CoupletIndex": 0}


def section(**fields):
    return {"Index": 0, "SectionType": "WholePoem", "VerseType": "First", **fields}


POEMS = [
    # Metre and rhyme on the poem itself.
    {"Id": 1, "Title": "a", "RhymeLetters": "ار", "Metre": {"Id": 7, "Rhythm": "فعولن"},
     "Verses": [verse(1, "Right", "یک دو"), verse(2, "Left", "سه چهار")],
     "Sections": [section(MetreId=7, RhymeLetters="ار")]},
    # Metre and rhyme only on the section, with an Arabic section.
    {"Id": 2, "Title": "b", "Verses": [verse(1, "Right", "یک دو"), verse(2, "Left", "پنج شش")],
     "Sections": [section(MetreId=7, RhymeLetters="ان", Language="ar")]},
    # Prose with an editorial comment.
    {"Id": 3, "Title": "c", "Language": "fa-IR", "PoemSummary": "هوش مصنوعی: خلاصه",
     "Verses": [verse(1, "Paragraph", "یک دو سه"), verse(2, "Comment", "یادداشت")], "Sections": []},
    # Free verse, stored as Single lines, without metre.
    {"Id": 4, "Title": "d", "Verses": [verse(1, "Single", "هفت هشت")], "Sections": [section()]},
]


def make_dataset(root):
    folder = root / "poets" / "poet-a"
    folder.mkdir(parents=True)
    for poem in POEMS:
        (folder / f"{poem['Id']}.json").write_text(json.dumps(poem, ensure_ascii=False), encoding="utf-8")
    manifest = {"SchemaVersion": 4, "PoemsCount": len(POEMS),
                "Poets": [{"Id": 10, "Nickname": "Poet A", "FullUrl": "/poet-a"}]}
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return root


def test_value_level_prefers_poem_then_section():
    assert value_level("x", ["y"]) == "poem"
    assert value_level(None, [None, 7]) == "section"
    assert value_level(" ", ["", None]) == "none"


def test_classify_text():
    assert classify_text(5, 0) == "verse"
    assert classify_text(0, 5) == "prose"
    assert classify_text(5, 5) == "mixed"
    assert classify_text(0, 0) == "empty"


def test_section_only_metre_and_language_are_extracted(tmp_path):
    root = make_dataset(tmp_path)
    poem, _, sections, *_ = extract_poem(root / "poets" / "poet-a" / "2.json", root, {})
    assert (poem["metre"], poem["metre_level"], poem["rhyme_level"]) == (None, "section", "section")
    assert (poem["language"], poem["language_tags"]) == (None, "ar")
    assert (sections[0]["rhyme_letters"], sections[0]["language"]) == ("ان", "ar")


def test_letter_count_ignores_punctuation_digits_and_diacritics():
    assert len(PERSIAN_LETTERS.findall("گُل، ۱۲؟ پـچ")) == 4


def test_dataset_version(tmp_path):
    git = lambda *args: subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c",
        "user.email=t@example.invalid", *args], check=True, capture_output=True, text=True).stdout.strip()
    git("init")
    (tmp_path / "file").write_text("a")
    git("add", ".")
    git("commit", "--no-gpg-sign", "-m", "x")
    assert dataset_version(tmp_path) == {"commit": git("rev-parse", "HEAD"), "modified": False}
    (tmp_path / "file").write_text("b")
    assert dataset_version(tmp_path)["modified"] is True
    (tmp_path / "inner").mkdir()
    assert dataset_version(tmp_path / "inner") == {"commit": None, "modified": None}


def test_full_run_reports_and_publishes(tmp_path):
    out = tmp_path / "out"
    metrics = run_audit(RunConfig(data_dir=make_dataset(tmp_path / "data"), output_dir=out))
    checks = {c["check"]: c["affected_records"] for c in json.loads((out / "quality_checks.json").read_text())}
    assert metrics["poem_records"] == 4
    assert checks["No poem-level metre"] == 3
    assert checks["No metre at any level"] == 2
    assert checks["No metre at any level, excluding prose"] == 1
    assert checks["Contains prose"] == 1
    assert checks["Has a non-Persian language tag"] == 1
    assert metrics["machine_marked_summaries"] == 1

    with (out / "results" / "tables" / "text_kinds.csv").open(encoding="utf-8-sig") as handle:
        kinds = {row["text_kind"]: row for row in csv.DictReader(handle)}
    assert kinds["prose"]["prose_words"] == "3" and kinds["prose"]["comment_words"] == "1"
    assert kinds["verse"]["verse_words"] == "10"

    scope = json.loads((out / "results" / "assets" / "asset_manifest.json").read_text())["charts"]
    assert len(scope) == 11 and all({"population", "records", "filter"} <= c.keys() for c in scope)
    published = [p for p in (out / "results").rglob("*") if p.is_file()]
    assert not any(p.name in {"poems.csv", "verses.csv", "duplicate_poems.csv"} for p in published)
    assert not any(str(tmp_path) in p.read_text() for p in published if p.suffix in {".json", ".csv"})
