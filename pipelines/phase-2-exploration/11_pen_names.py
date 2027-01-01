"""Remove pen names from the candidate ghazals and measure how well it works (#17).

Reads data/processed/candidates.parquet and writes tables/pen_names.csv, and the supporting tables
pen_names_summary.csv and pen_names_sample.csv, 30 random removals to be read by hand. The sample is
only drawn if its file is missing, because the file also holds the judgements of the reader.
"""

import pandas as pd

from poetry_mining.paths import PROCESSED, tables_dir
from poetry_mining.text import (
    SIGNATURE_LINES,
    find_pen_names,
    load_pen_names,
    remove_pen_names,
    whole_words,
)

SEED = 42
SAMPLE = 30


def endings(texts: pd.Series) -> pd.Series:
    return texts.map(lambda text: "\n".join(text.split("\n")[-SIGNATURE_LINES:]))


def share_signed(poems: pd.DataFrame, text_column: str, names: pd.DataFrame) -> pd.Series:
    """Share of each poet's ghazals whose last four lines have one of the poet's own names."""
    ends = endings(poems[text_column])
    return pd.Series(
        {
            slug: ends[poems["poet_slug"] == slug].str.contains(whole_words(own)).mean()
            for slug, own in names.groupby("poet_slug")["pen_name"]
        }
    )


def main():
    poems = pd.read_parquet(
        PROCESSED / "candidates.parquet", columns=["poem_id", "poet_slug", "text_clean"]
    )
    names = pd.DataFrame(load_pen_names(), columns=["poet_slug", "pen_name", "ambiguous"])
    poems["text"] = poems["text_clean"].map(remove_pen_names)
    lines = poems["text_clean"].str.count("\n") + 1
    if not (poems["text"].str.count("\n") + 1).equals(lines):
        raise SystemExit("Removing pen names changed the number of lines of a poem.")

    table = pd.DataFrame(
        {
            "ghazals": poems["poet_slug"].value_counts(),
            "share_before": share_signed(poems, "text_clean", names),
            "share_after": share_signed(poems, "text", names),
        }
    )
    table = table.rename_axis("poet_slug").sort_index().reset_index()

    removals = pd.DataFrame(
        [
            (poem.poem_id, poem.poet_slug, line, start, name)
            for poem in poems.itertuples()
            for line, start, name in find_pen_names(poem.text_clean)
        ],
        columns=["poem_id", "poet_slug", "line", "start", "pen_name"],
    )
    own = set(zip(names["poet_slug"], names["pen_name"]))
    removals["own_name"] = [
        pair in own for pair in zip(removals["poet_slug"], removals["pen_name"])
    ]
    line_counts = removals["poem_id"].map(lines.set_axis(poems["poem_id"]))
    in_ending = removals["line"] >= line_counts - SIGNATURE_LINES
    words = poems["text_clean"].str.split().str.len().sum()
    words_after = poems["text"].str.split().str.len().sum()
    summary = {
        "ghazals": len(poems),
        "share_signed_before": (table["share_before"] * table["ghazals"]).sum() / len(poems),
        "share_signed_after": (table["share_after"] * table["ghazals"]).sum() / len(poems),
        "names_removed": len(removals),
        "names_removed_of_the_poet": removals["own_name"].sum(),
        "names_removed_of_others": (~removals["own_name"]).sum(),
        "names_removed_before_the_ending": (~in_ending).sum(),
        "ghazals_changed": removals["poem_id"].nunique(),
        "words_removed": words - words_after,
        "share_of_words_removed": (words - words_after) / words,
        "lines_left_empty": (
            poems["text"].str.split("\n").map(lambda text: text.count("")).sum()
            - poems["text_clean"].str.split("\n").map(lambda text: text.count("")).sum()
        ),
    }

    sample = removals.sample(SAMPLE, random_state=SEED).sort_values(["poem_id", "line"])
    texts = poems.set_index("poem_id")["text_clean"]
    sample["text"] = [texts[row.poem_id].split("\n")[row.line] for row in sample.itertuples()]

    tables_dir(2).mkdir(parents=True, exist_ok=True)
    tables = {
        "pen_names.csv": table,
        "pen_names_summary.csv": pd.DataFrame(summary.items(), columns=["measure", "value"]),
        "pen_names_sample.csv": sample[["poem_id", "poet_slug", "pen_name", "own_name", "text"]],
    }
    if (tables_dir(2) / "pen_names_sample.csv").exists():
        del tables["pen_names_sample.csv"]
    for name, frame in tables.items():
        frame.to_csv(tables_dir(2) / name, index=False, encoding="utf-8")
    print(tables["pen_names_summary.csv"].to_string(index=False))


if __name__ == "__main__":
    main()
