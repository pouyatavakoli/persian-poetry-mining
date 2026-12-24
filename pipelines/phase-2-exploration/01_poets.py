"""Build the table of poets: when and where they lived, and how much of their work we have.

Reads the poet files of the dataset and the audit database, and writes tables/poets.csv.
Years are lunar Hijri.
"""

import argparse
import json
from pathlib import Path

import pandas as pd

from poetry_mining.database import load_poems
from poetry_mining.paths import DATASET, tables_dir

COLUMNS = [
    "poet_slug",
    "poet_id",
    "poet",
    "birth_year",
    "death_year",
    "century",
    "date_confirmed",
    "birth_place",
    "poems",
    "verse_words",
    "main_source",
]


def century_of(death_year: int | None) -> str:
    """Return the Hijri century of a year of death, or "unknown" if the year is missing or 0."""
    return str((death_year - 1) // 100 + 1) if death_year else "unknown"


def read_poets(dataset: Path) -> pd.DataFrame:
    """Return one row per poet, from poets/<poet_slug>/poet.json."""
    files = sorted((dataset / "poets").glob("*/poet.json"))
    if not files:
        raise SystemExit(
            f"No poet files in {dataset}. Follow docs/audit-guide.md to download them."
        )
    rows = []
    for file in files:
        poet = json.loads(file.read_text(encoding="utf-8-sig"))
        rows.append(
            {
                "poet_slug": file.parent.name,
                "poet_id": poet["Id"],
                "poet": poet["Nickname"],
                "birth_year": poet.get("BirthYearInLHijri"),
                "death_year": poet.get("DeathYearInLHijri"),
                "century": century_of(poet.get("DeathYearInLHijri")),
                "date_confirmed": poet["ValidDeathDate"],
                "birth_place": poet.get("BirthPlace"),
            }
        )
    # Int64 keeps years whole even if one is missing.
    return pd.DataFrame(rows).astype({"birth_year": "Int64", "death_year": "Int64"})


def summarise_poems() -> pd.DataFrame:
    """Return the number of poems and verse words, and the most frequent source, of each poet."""
    poems = load_poems(["poet_slug", "verse_words", "source_name"])
    return poems.groupby("poet_slug", as_index=False).agg(
        poems=("poet_slug", "size"),
        verse_words=("verse_words", "sum"),
        # mode() sorts tied sources, so the first one in the alphabet wins.
        main_source=("source_name", lambda sources: sources.mode().iloc[0]),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATASET, help="folder of the dataset")
    dataset = parser.parse_args().data

    poets = read_poets(dataset).merge(
        summarise_poems(), on="poet_slug", how="outer", validate="one_to_one", indicator=True
    )
    unmatched = poets.loc[poets["_merge"] != "both", "poet_slug"].tolist()
    if unmatched:
        raise SystemExit(f"Poets in only one of the dataset and the database: {unmatched}")

    poets = poets[COLUMNS].sort_values("poet_slug")
    output = tables_dir(2) / "poets.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    poets.to_csv(output, index=False)
    unconfirmed = (~poets["date_confirmed"]).sum()
    print(f"{len(poets)} poets, {unconfirmed} with unconfirmed dates: {output}")


if __name__ == "__main__":
    main()
