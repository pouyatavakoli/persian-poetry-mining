"""Checks of the hand-made list of pen names, resources/pen_names.csv."""

import csv
from importlib.resources import files

import pytest

from poetry_mining.paths import tables_dir
from poetry_mining.text import clean_text, remove_pen_names


@pytest.fixture(scope="module")
def rows():
    file = files("poetry_mining") / "resources" / "pen_names.csv"
    lines = file.read_text(encoding="utf-8").splitlines()
    reader = csv.DictReader(lines)
    assert reader.fieldnames == ["poet_slug", "pen_name", "ambiguous", "note"]
    return list(reader)


def test_names_look_like_cleaned_text(rows):
    assert [row["pen_name"] for row in rows] == [clean_text(row["pen_name"]) for row in rows]


def test_ambiguous_is_yes_or_no(rows):
    assert {row["ambiguous"] for row in rows} <= {"yes", "no"}


def test_every_row_says_where_the_name_was_found(rows):
    assert all(row["note"].strip() for row in rows)


def test_rows_are_sorted_and_unique(rows):
    keys = [(row["poet_slug"], row["pen_name"]) for row in rows]
    assert keys == sorted(set(keys))


def test_a_name_is_ambiguous_for_every_poet_or_for_none(rows):
    # A name that two poets share would otherwise be removed by two different rules.
    marks = {}
    for row in rows:
        marks.setdefault(row["pen_name"], set()).add(row["ambiguous"])
    assert [name for name, values in marks.items() if len(values) > 1] == []


def test_every_candidate_poet_has_a_row(rows):
    with (tables_dir(2) / "typing_habits.csv").open(encoding="utf-8") as file:
        candidates = {row["poet_slug"] for row in csv.DictReader(file)}
    assert len(candidates) == 61
    assert {row["poet_slug"] for row in rows} == candidates


@pytest.mark.parametrize(
    "form", ["عطارم", "خاقانیم", "خواجوست", "بقاسم", "کابن یمین", "مفخر تبریزیان", "حزبن"]
)
def test_forms_of_a_name_are_removed_from_an_ending(form):
    assert remove_pen_names(f"گل شکفت\nای {form} برخیز") == "گل شکفت\nای برخیز"


@pytest.mark.parametrize("word", ["خمش", "خاموش", "خامش", "خموش"])
def test_words_for_silent_are_not_names_and_are_kept(word):
    text = f"گل شکفت\nدل {word} ماند"
    assert remove_pen_names(text) == text
