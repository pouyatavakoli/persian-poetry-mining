"""Compare poem lengths across forms and form mixes across poets.

Does not repeat the Phase 1 chart of poems per form (report_forms.png and poem_forms.csv).
Uses only verse records (text_kind == 'verse') and the form of a poem's single whole-poem
section. Writes tables/length_by_form.csv, tables/forms_by_poet.csv,
figures/length_by_form.png and figures/forms_by_poet.png.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, NullFormatter

from poetry_mining.database import load_poems, load_whole_sections
from poetry_mining.forms import (
    NO_SINGLE_FORM,
    forms_by_poet,
    length_by_form,
    poet_form_counts,
    verse_form_lengths,
)
from poetry_mining.paths import figures_dir, tables_dir
from poetry_mining.plotting import save_figure

NAVY, BLUE = "#14283f", "#2f6690"
# Darker than every grey in tab20, so that it is not mistaken for a form.
DARK_GREY = "#333333"

# English labels for poets likely to be among the ten largest.
POET_NAMES = {
    "saeb": "Saeb",
    "moulavi": "Rumi",
    "attar": "Attar",
    "jami": "Jami",
    "bidel": "Bidel",
    "taleb": "Taleb Amoli",
    "shahnematollah": "Shah Nimatullah",
    "ahli": "Ahli Shirazi",
    "waqif": "Vaqef Lahori",
    "khosro": "Amir Khusrau",
    "ebneyamin": "Ibn Yamin",
    "saadi": "Saadi",
    "safi": "Safi Ali Shah",
    "khajoo": "Khwaju Kermani",
    "jahan": "Jahan Malek Khatun",
}


def poet_label(slug: str) -> str:
    """Return a readable English label for a poet slug."""
    return POET_NAMES.get(slug, slug)


def plot_lengths(lengths: pd.DataFrame, table: pd.DataFrame) -> Figure:
    """Draw a log-scale box plot of verse_words for the forms in table (in table order)."""
    forms = table["poem_format"].tolist()
    data = [lengths.loc[lengths["poem_format"] == form, "verse_words"].to_numpy() for form in forms]
    labels = [f"{form}\n({poems:,})" for form, poems in zip(forms, table["poems"])]
    total = int(table["poems"].sum())

    fig, ax = plt.subplots(figsize=(9, 5.5))
    boxes = ax.boxplot(
        data,
        tick_labels=labels,
        widths=0.55,
        patch_artist=True,
        showfliers=False,
        boxprops={"facecolor": "#d6e4f0", "edgecolor": BLUE, "linewidth": 1.2},
        whiskerprops={"color": BLUE, "linewidth": 1.2},
        capprops={"color": BLUE, "linewidth": 1.2},
        # Above the boxes, which would otherwise cover the median lines.
        medianprops={"color": NAVY, "linewidth": 2, "zorder": 4},
    )
    for box in boxes["boxes"]:
        box.set_zorder(3)

    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _pos: f"{value:,.0f}"))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.grid(axis="y", which="major", linestyle=":", alpha=0.5, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)

    fig.suptitle("Poem length by poetic form (log scale)", fontsize=13, fontweight="bold")
    ax.set_title(
        f"{total:,} verse poems (text_kind = 'verse') in the six largest forms with a named "
        "single whole-poem section\n"
        "Boxes span Q1–Q3, line is median, whiskers 1.5×IQR; outliers hidden",
        fontsize=9.5,
    )
    ax.set_xlabel("Poetic form (number of verse poems)")
    ax.set_ylabel("Verse words per poem (log scale)")
    fig.tight_layout()
    return fig


def plot_forms_by_poet(shares: pd.DataFrame, counts: pd.DataFrame) -> Figure:
    """Draw a 100% stacked bar chart of form percentages for each poet (rows of shares)."""
    slugs = shares.index.tolist()
    labels = [poet_label(slug) for slug in slugs]
    named = [col for col in shares.columns if col != NO_SINGLE_FORM]
    palette = plt.get_cmap("tab20").colors
    colors = {form: palette[i % len(palette)] for i, form in enumerate(named)}
    colors[NO_SINGLE_FORM] = DARK_GREY

    fig, ax = plt.subplots(figsize=(10.5, 6))
    left = np.zeros(len(slugs))
    x = np.arange(len(slugs))
    for form in shares.columns:
        values = shares[form].to_numpy(dtype=float)
        ax.bar(
            x,
            values,
            bottom=left,
            width=0.72,
            label=form,
            color=colors[form],
            edgecolor="white",
            linewidth=0.5,
        )
        r, g, b = to_rgb(colors[form])
        luminance = 0.299 * r + 0.587 * g + 0.114 * b
        text_color = "white" if luminance < 0.55 else NAVY
        for xi, (bottom, value) in enumerate(zip(left, values)):
            if value >= 8:
                ax.text(
                    xi,
                    bottom + value / 2,
                    f"{value:.0f}%",
                    ha="center",
                    va="center",
                    color=text_color,
                    fontsize=8.5,
                )
        left += values

    ax.set_ylim(0, 100)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=30, ha="right", rotation_mode="anchor")
    ax.set_xlabel("Poet (ten with most verse poems, in descending order)")
    ax.set_ylabel("Share of the poet's verse poems (%)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title(
        f"{int(counts.to_numpy().sum()):,} verse poems (text_kind = 'verse') across {len(slugs)} poets; "
        "each bar sums to 100%\n"
        "'No single form' = no single whole-poem section with a form label",
        fontsize=9.5,
    )
    fig.suptitle("Poetic form mix of the ten poets with the most poems", fontsize=13, fontweight="bold")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), frameon=False, fontsize=9)
    fig.tight_layout()
    return fig


def main():
    poems = load_poems(["poem_id", "poet_slug", "text_kind", "verse_words"])
    sections = load_whole_sections()
    verse_poems = poems.loc[poems["text_kind"] == "verse"]

    tables = tables_dir(2)
    tables.mkdir(parents=True, exist_ok=True)

    lengths = verse_form_lengths(poems, sections)
    table = length_by_form(poems, sections, n=6)
    table.to_csv(tables / "length_by_form.csv", index=False, encoding="utf-8")
    print(f"{len(table)} rows: {tables / 'length_by_form.csv'}")

    counts = poet_form_counts(verse_poems, sections, n=10)
    shares = forms_by_poet(verse_poems, sections, n=10)
    poet_table = (
        counts.stack()
        .rename("poems")
        .to_frame()
        .join(shares.stack().rename("percent"), how="left")
        .reset_index()
        .rename(columns={"level_0": "poet_slug", "level_1": "poem_format"})
    )
    poet_table.columns = ["poet_slug", "poem_format", "poems", "percent"]
    poet_table.to_csv(tables / "forms_by_poet.csv", index=False, encoding="utf-8")
    print(f"{len(poet_table)} rows: {tables / 'forms_by_poet.csv'}")

    length_path = save_figure(
        plot_lengths(lengths, table), figures_dir(2) / "length_by_form.png"
    )
    print(f"Figure: {length_path}")

    poet_path = save_figure(
        plot_forms_by_poet(shares, counts), figures_dir(2) / "forms_by_poet.png"
    )
    print(f"Figure: {poet_path}")

    print(table.to_string(index=False))
    print(counts.to_string())
    print(shares.round(2).to_string())


if __name__ == "__main__":
    main()
