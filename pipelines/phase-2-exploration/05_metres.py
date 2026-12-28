"""Chart the use of metres among the candidate ghazals and test poet-metre association.

Reads data/processed/candidates.parquet (#6), tables/poets.csv (#5) and metres.json from
the dataset clone. Joins metre names by metre_id, keeps missing metres as "unknown", and
writes figures/metres.png, figures/metre_by_poet.png, tables/metre_association.csv and
supporting tables. notes/metres.md is written by hand from those tables.
"""

import pandas as pd

from poetry_mining.metres import (
    HEATMAP_METRES,
    TOP_METRES,
    add_metre_names,
    metre_association_table,
    metre_counts,
    plot_metre_by_poet,
    plot_top_metres,
    poet_death_order,
    poet_metre_long_table,
    poet_metre_shares,
    poet_metre_summary,
    read_metre_names,
    top_named_metres,
)
from poetry_mining.paths import DATASET, PROCESSED, figures_dir, tables_dir
from poetry_mining.plotting import save_figure


def load_inputs() -> tuple[pd.DataFrame, pd.DataFrame, dict[int, str]]:
    """Load the three inputs, failing clearly if a dependency output is missing."""
    candidates_path = PROCESSED / "candidates.parquet"
    poets_path = tables_dir(2) / "poets.csv"
    metres_path = DATASET / "metres.json"

    missing = [p for p in (candidates_path, poets_path, metres_path) if not p.is_file()]
    if missing:
        raise SystemExit(
            "Missing required input files: "
            + ", ".join(str(p) for p in missing)
            + ". Run #5 (01_poets.py), #6 (02_candidates.py) and download the dataset first."
        )

    poems = pd.read_parquet(candidates_path, columns=["poem_id", "poet_slug", "poet", "metre_id"])
    poets = pd.read_csv(
        poets_path,
        usecols=["poet_slug", "death_year", "date_confirmed"],
        dtype={"poet_slug": str, "date_confirmed": bool},
    )
    names = read_metre_names(metres_path)
    return poems, poets, names


def main():
    poems, poets, names = load_inputs()
    poems = add_metre_names(poems, names, metre_id_col="metre_id", output_col="metre")

    out_tables = tables_dir(2)
    out_figures = figures_dir(2)
    out_tables.mkdir(parents=True, exist_ok=True)
    out_figures.mkdir(parents=True, exist_ok=True)

    all_counts = metre_counts(poems, metre_col="metre")
    top15 = top_named_metres(poems, n=TOP_METRES, metre_col="metre", names=names)
    top12 = top_named_metres(poems, n=HEATMAP_METRES, metre_col="metre", names=names)
    top12_metres = list(top12["metre"])

    order = poet_death_order(poems, poets, poet_col="poet_slug")
    slugs = list(order["poet_slug"])

    association = metre_association_table(poems, metre_col="metre")
    long_table = poet_metre_long_table(poems, order, top12, metre_col="metre")
    summary = poet_metre_summary(poems, order, top12_metres, metre_col="metre")

    association.to_csv(out_tables / "metre_association.csv", index=False, encoding="utf-8")
    all_counts.to_csv(out_tables / "metre_counts.csv", index=False, encoding="utf-8")
    top15.to_csv(out_tables / "metres.csv", index=False, encoding="utf-8")
    long_table.to_csv(out_tables / "metre_by_poet.csv", index=False, encoding="utf-8")
    summary.to_csv(out_tables / "poet_metre_summary.csv", index=False, encoding="utf-8")

    association_map = dict(zip(association["measure"], association["value"]))
    shares = poet_metre_shares(poems, slugs, top12_metres, metre_col="metre")

    total_poems = len(poems)
    unknown_poems = int(association_map["unknown_metre_ghazals"])
    poets_with_unknown = int(association_map["poets_with_unknown_metre"])
    unconfirmed_poets = int((~order["date_confirmed"]).sum())

    fig1 = plot_top_metres(
        top15, total_poems=total_poems, poet_count=len(slugs), unknown_poems=unknown_poems
    )
    save_figure(fig1, out_figures / "metres.png")

    fig2 = plot_metre_by_poet(
        shares,
        poet_labels=list(order["poet"]),
        top=top12,
        total_poems=total_poems,
        unknown_poems=unknown_poems,
        poets_with_unknown=poets_with_unknown,
        unconfirmed_poets=unconfirmed_poets,
    )
    save_figure(fig2, out_figures / "metre_by_poet.png")

    print(
        f"{total_poems:,} candidate ghazals, {len(slugs)} poets, "
        f"{unknown_poems:,} unknown metre ({100 * unknown_poems / total_poems:.2f}%).\n"
        f"Cramer's V (all metres incl. unknown) = {association_map['cramers_v']:.6f}; "
        f"known metres only = {association_map['cramers_v_known_metres']:.6f}.\n"
        f"Wrote {out_tables / 'metre_association.csv'} and figures to {out_figures}"
    )


if __name__ == "__main__":
    main()
