"""Select the ghazals that are good enough for modelling.

Writes data/processed/candidates.parquet, and the number of poems left after each filter to
tables/filter_counts.csv.
"""

import pandas as pd

from poetry_mining.database import load_poems, load_verses, load_whole_sections
from poetry_mining.paths import PROCESSED, tables_dir
from poetry_mining.text import clean_text

MIN_COUPLETS = 4
MIN_POEMS_PER_POET = 300

SITE = "https://ganjoor.net"

COLUMNS = [
    "poem_id",
    "poet_slug",
    "poet",
    "source_name",
    "metre_id",
    "rhyme_letters",
    "couplet_count",
    "full_url",
    "text_raw",
    "text_clean",
]


def is_persian_only(language_tags: str | None) -> bool:
    """Return whether a comma-separated list of tags has none other than fa-IR."""
    tags = {tag.strip() for tag in (language_tags or "").split(",")}
    return tags <= {"", "fa-IR"}


def select_ghazals() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Apply the filters in order. Return the poems left, and the counts after each filter."""
    poems = load_poems(
        [
            "poem_id",
            "poet_slug",
            "poet",
            "source_name",
            "full_url",
            "text_kind",
            "language_tags",
            "text_sha256",
            "couplet_count_observed",
        ]
    ).rename(columns={"couplet_count_observed": "couplet_count"})
    # Copies are looked for in the whole database, so this comes before any filter.
    poems["has_copy"] = poems.duplicated("text_sha256", keep=False)

    # Metre and rhyme come from the sections, because they are often missing in the poems table.
    sections = load_whole_sections()
    ghazals = sections[sections["poem_format"] == "Ghazal"]
    poems = poems.merge(ghazals, on="poem_id", validate="one_to_one")

    counts = []

    def record(step: str) -> None:
        counts.append({"step": step, "poems": len(poems), "poets": poems["poet_slug"].nunique()})

    record("One whole-poem section, a ghazal")

    poems = poems[poems["text_kind"] == "verse"]
    record("Verse only")

    poems = poems[poems["language_tags"].fillna("").map(is_persian_only)]
    record("Persian only")

    poems = poems[~poems["has_copy"]]
    record("No exact copy in the database")

    poems = poems[poems["couplet_count"] >= MIN_COUPLETS]
    record(f"At least {MIN_COUPLETS} couplets")

    poems_of_poet = poems.groupby("poet_slug")["poem_id"].transform("size")
    poems = poems[poems_of_poet >= MIN_POEMS_PER_POET]
    record(f"Poet has at least {MIN_POEMS_PER_POET} poems left")

    return poems, pd.DataFrame(counts)


def build_texts(poem_ids: pd.Series) -> pd.DataFrame:
    """Return the raw and the clean text of each poem, with one half-line per line."""
    verses = load_verses(poem_ids)
    verses = verses[verses["position"] != "Comment"]
    texts = verses.groupby("poem_id")["text_raw"].agg("\n".join).reset_index()
    texts["text_clean"] = texts["text_raw"].map(clean_text)
    return texts


def main():
    poems, counts = select_ghazals()
    print(counts.to_string(index=False))

    candidates = poems.merge(build_texts(poems["poem_id"]), on="poem_id", validate="one_to_one")
    if len(candidates) != len(poems):
        raise SystemExit(f"{len(poems) - len(candidates)} selected poems have no verses.")
    candidates["full_url"] = SITE + candidates["full_url"]

    tables_dir(2).mkdir(parents=True, exist_ok=True)
    counts.to_csv(tables_dir(2) / "filter_counts.csv", index=False)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    output = PROCESSED / "candidates.parquet"
    candidates[COLUMNS].to_parquet(output, index=False)
    print(f"{len(candidates)} ghazals: {output}")


if __name__ == "__main__":
    main()
