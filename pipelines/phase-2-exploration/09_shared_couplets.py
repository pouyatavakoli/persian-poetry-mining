"""Group the candidate ghazals that share couplets or are near copies of each other.

Reads data/processed/candidates.parquet. Writes data/processed/groups.parquet and, in tables/,
shared_couplets.csv, shared_couplets_summary.csv, near_copies.csv, altered_copies.csv and
shared_couplets_sample.csv. Takes about two minutes and 2 GB of memory.
"""

import pandas as pd

from poetry_mining.couplets import (
    altered_copies,
    count_poem_pairs,
    count_poet_pairs,
    find_shared_couplets,
    group_poems,
    most_similar_poems,
    near_copies,
)
from poetry_mining.paths import PROCESSED, tables_dir

SEED = 42
MAX_GROUP = 50
COMPARE_SIMILARITY = 0.4
REPORT_SIMILARITY = 0.6
JOIN_SIMILARITY = 0.7
MIN_ALTERED_COUPLETS = 2
SAMPLE = 20


def largest_group(groups: pd.DataFrame) -> int:
    return int(groups["group_id"].value_counts().max())


def add_poets(pairs: pd.DataFrame, poet_of: pd.Series) -> pd.DataFrame:
    """Add the poets of both poems after their IDs."""
    pairs = pairs.copy()
    pairs.insert(1, "poet_a", pairs["poem_a"].map(poet_of))
    pairs.insert(3, "poet_b", pairs["poem_b"].map(poet_of))
    return pairs


def main():
    poems = pd.read_parquet(
        PROCESSED / "candidates.parquet", columns=["poem_id", "poet_slug", "text_clean"]
    )
    poet_of = poems.set_index("poem_id")["poet_slug"]

    shared = find_shared_couplets(poems)
    pairs = count_poem_pairs(shared)
    minimum_shared = 1
    groups = group_poems(poems["poem_id"], pairs)
    if largest_group(groups) > MAX_GROUP:
        minimum_shared = 2
        groups = group_poems(poems["poem_id"], pairs[pairs["couplets"] >= minimum_shared])
        print(f"A group had more than {MAX_GROUP} poems, so two shared couplets are needed.")
    exact_sizes = groups["group_id"].value_counts()

    compared = near_copies(most_similar_poems(poems, groups), COMPARE_SIMILARITY)
    similar = compared[compared["similarity"] >= REPORT_SIMILARITY]
    joined = similar[similar["similarity"] >= JOIN_SIMILARITY]
    linked = pairs[pairs["couplets"] >= minimum_shared]
    groups = group_poems(
        poems["poem_id"], pd.concat([linked[["poem_a", "poem_b"]], joined[["poem_a", "poem_b"]]])
    )
    altered = altered_copies(poems, groups, compared, MIN_ALTERED_COUPLETS)
    links = [table[["poem_a", "poem_b"]] for table in (linked, joined, altered)]
    groups = group_poems(poems["poem_id"], pd.concat(links))
    sizes = groups["group_id"].value_counts()
    if not groups["poem_id"].is_unique or set(groups["poem_id"]) != set(poems["poem_id"]):
        raise SystemExit("Some candidate does not have exactly one group.")
    if sizes.max() > MAX_GROUP:
        raise SystemExit(f"A group has more than {MAX_GROUP} poems.")

    poet_pairs = count_poet_pairs(shared, poet_of.to_dict())
    same_poet = pairs["poem_a"].map(poet_of) == pairs["poem_b"].map(poet_of)
    summary = {
        "ghazals": len(poems),
        "shared_couplets": len(shared),
        "pairs_of_poems": len(pairs),
        "pairs_by_one_poet": int(same_poet.sum()),
        "minimum_shared_couplets": minimum_shared,
        "groups_exact": int((exact_sizes > 1).sum()),
        "largest_group_exact": int(exact_sizes.max()),
        "near_copies_from_0.6": len(similar),
        "near_copies_from_0.7": len(joined),
        "altered_copies": len(altered),
        "altered_copies_by_one_poet": int(
            (altered["poem_a"].map(poet_of) == altered["poem_b"].map(poet_of)).sum()
        ),
        "groups": len(sizes),
        "groups_with_several_poems": int((sizes > 1).sum()),
        "poems_in_those_groups": int(sizes[sizes > 1].sum()),
        "largest_group": int(sizes.max()),
    }
    sample = pairs.sample(n=SAMPLE, random_state=SEED).sort_values(["poem_a", "poem_b"])

    groups.to_parquet(PROCESSED / "groups.parquet", index=False)
    tables = {
        "shared_couplets.csv": poet_pairs,
        "shared_couplets_summary.csv": pd.DataFrame(
            {"measure": summary.keys(), "value": summary.values()}
        ),
        "near_copies.csv": add_poets(similar, poet_of).round({"similarity": 3}),
        "altered_copies.csv": add_poets(altered, poet_of),
        "shared_couplets_sample.csv": add_poets(sample, poet_of),
    }
    tables_dir(2).mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(tables_dir(2) / name, index=False)
        print(f"{len(table)} rows: {tables_dir(2) / name}")
    print(tables["shared_couplets_summary.csv"].to_string(index=False))


if __name__ == "__main__":
    main()
