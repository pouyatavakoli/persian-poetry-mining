"""Show how unevenly poets and centuries are represented in the whole dataset.

Reads tables/poets.csv. Writes figures/poems_by_century.png, tables/centuries.csv and
tables/imbalance.csv. Centuries are lunar Hijri.
"""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import StrMethodFormatter

from poetry_mining.centuries import century_totals
from poetry_mining.imbalance import gini, share_of_largest
from poetry_mining.paths import figures_dir, tables_dir
from poetry_mining.plotting import save_figure

PANELS = {"poets": "Poets", "poems": "Poems (records)", "verse_words": "Words of verse"}
CONFIRMED, UNCONFIRMED = "#1f4e79", "#a9c6e3"


def plot_centuries(totals: pd.DataFrame, records: int) -> Figure:
    """Draw one panel of stacked bars for each measure."""
    fig, axes = plt.subplots(len(PANELS), 1, figsize=(10, 10), sharex=True)
    for ax, (measure, label) in zip(axes, PANELS.items()):
        confirmed = totals[(measure, True)]
        unconfirmed = totals[(measure, False)]
        ax.bar(totals.index, confirmed, color=CONFIRMED, label="Date confirmed")
        ax.bar(
            totals.index,
            unconfirmed,
            bottom=confirmed,
            color=UNCONFIRMED,
            label="Date not confirmed",
        )
        ax.set_ylabel(label)
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    axes[0].legend()
    axes[-1].set_xlabel("Century of the poet's death (lunar Hijri)")
    fig.suptitle(f"Poets, poems and verse words by century\nAll {records:,} records, including prose")
    fig.tight_layout()
    return fig


def imbalance_table(poems_per_poet: pd.Series) -> pd.DataFrame:
    """Return how uneven the number of poems per poet is, one measure per row."""
    measures = {
        "share_top_10": share_of_largest(poems_per_poet, 10),
        "gini": gini(poems_per_poet),
    }
    return pd.DataFrame({"measure": measures.keys(), "value": measures.values()}).round(4)


def flat_columns(totals: pd.DataFrame) -> pd.DataFrame:
    """Turn the column pairs into names such as poems_confirmed, for the CSV file."""
    names = [f"{m}_{'confirmed' if c else 'unconfirmed'}" for m, c in totals.columns]
    return totals.set_axis(names, axis="columns").rename_axis("century").reset_index()


def main():
    # As text, because a century can also be "unknown".
    poets = pd.read_csv(tables_dir(2) / "poets.csv", dtype={"century": str})

    totals = century_totals(poets)
    output = save_figure(
        plot_centuries(totals, poets["poems"].sum()), figures_dir(2) / "poems_by_century.png"
    )
    print(f"{len(totals)} centuries: {output}")

    tables = {
        "centuries.csv": flat_columns(totals),
        "imbalance.csv": imbalance_table(poets["poems"]),
    }
    for name, table in tables.items():
        table.to_csv(tables_dir(2) / name, index=False)
        print(f"{len(table)} rows: {tables_dir(2) / name}")


if __name__ == "__main__":
    main()
