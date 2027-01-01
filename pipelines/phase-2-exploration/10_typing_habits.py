"""Measure typing habits by poet and digitisation source (#15).

Reads data/processed/candidates.parquet (#6) and writes tables/typing_habits.csv (the
required per-poet table), supporting tables typing_habits_measures.csv,
typing_habits_sources.csv, typing_habits_poet_sources.csv, typing_habits_group_summary.csv,
typing_habits_summary.csv and typing_habits_mi_tokens.csv, and
figures/typing_habits.png. notes/typing_habits.md is written by hand from these tables.
"""

import pandas as pd

from poetry_mining.paths import PROCESSED, figures_dir, tables_dir
from poetry_mining.plotting import save_figure
from poetry_mining.typing_habits import (
    TOP_MEASURES,
    chart_group_summary_table,
    chart_groups_for_poets,
    measure_summary_table,
    mi_joined_top_tokens,
    plot_typing_habits,
    poet_clean_measures,
    poet_source_breakdown,
    poet_typing_table,
    select_top_measures,
    source_summary_table,
    summary_counts,
)


def load_candidates() -> pd.DataFrame:
    """Load the columns needed from data/processed/candidates.parquet, failing clearly."""
    path = PROCESSED / "candidates.parquet"
    if not path.is_file():
        raise SystemExit(
            f"Missing {path}. Run pipelines/phase-2-exploration/02_candidates.py (#6) first."
        )
    return pd.read_parquet(
        path, columns=["poet_slug", "source_name", "text_raw", "text_clean"]
    )


def main():
    candidates = load_candidates()

    out_tables = tables_dir(2)
    out_figures = figures_dir(2)
    out_tables.mkdir(parents=True, exist_ok=True)
    out_figures.mkdir(parents=True, exist_ok=True)

    table = poet_typing_table(candidates)
    clean_table = poet_clean_measures(candidates)
    chart_groups = chart_groups_for_poets(candidates, table)
    selected = select_top_measures(table, n=TOP_MEASURES)

    tables = {
        "typing_habits.csv": table,
        "typing_habits_measures.csv": measure_summary_table(table, clean_table, selected),
        "typing_habits_sources.csv": source_summary_table(candidates, table),
        "typing_habits_poet_sources.csv": poet_source_breakdown(candidates),
        "typing_habits_group_summary.csv": chart_group_summary_table(table, chart_groups),
        "typing_habits_summary.csv": summary_counts(candidates, table, chart_groups),
        "typing_habits_mi_tokens.csv": mi_joined_top_tokens(candidates, n=15),
    }
    for name, frame in tables.items():
        frame.to_csv(out_tables / name, index=False, encoding="utf-8")

    fig = plot_typing_habits(
        table,
        chart_groups,
        selected,
        tables["typing_habits_measures.csv"],
        ghazals_total=len(candidates),
    )
    figure_path = save_figure(fig, out_figures / "typing_habits.png")

    summary = tables["typing_habits_summary.csv"]
    summary_map = dict(zip(summary["measure"], summary["value"]))
    print(
        f"{len(candidates):,} candidate ghazals, {len(table)} poets, "
        f"{summary_map['sources']} sources "
        f"({summary_map['poets_with_one_source']} poets with one source, "
        f"{summary_map['sources_with_one_poet']} sources with one poet).\n"
        f"Plotted measures (largest std across poets first): {', '.join(selected)}.\n"
        f"Wrote {len(tables)} tables to {out_tables} and figure to {figure_path}"
    )


if __name__ == "__main__":
    main()
