"""Descriptive statistics, outliers and figures of the Phase 1 report.

Reads the audit database (run ganjoor-audit first). Writes CSV tables and PNG figures to
reports/phase-1-data-audit/.
"""

import sqlite3
from contextlib import closing

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from poetry_mining.paths import AUDIT_DB, figures_dir, tables_dir
from poetry_mining.plotting import save_figure

NAVY, BLUE, GOLD, SAND, GREY = "#14283f", "#2f6690", "#c99a3f", "#e8d5ab", "#aab6c2"
POET_NAMES = {
    "saeb": "Saeb", "moulavi": "Rumi", "attar": "Attar", "jami": "Jami", "bidel": "Bidel",
    "taleb": "Taleb Amoli", "shahnematollah": "Shah Nimatullah", "ahli": "Ahli Shirazi",
    "vaghef": "Vaqef Lahori", "waqif": "Vaqef Lahori", "khosro": "Amir Khusrau", "amirkhosro": "Amir Khusrau", "ebneyamin": "Ibn Yamin",
    "saadi": "Saadi", "safi": "Safi Ali Shah", "khajoo": "Khwaju Kermani",
    "jahan": "Jahan Malek Khatun",
}
FORM_NAMES = {
    "Ghazal": "Ghazal", "Robaee": "Robaee (quatrain)", "Masnavi": "Masnavi",
    "Generic": "Generic", "Ghete": "Qete (fragment)", "Ghaside": "Qasida",
}


def style():
    plt.rcParams.update({
        "font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "text.color": NAVY,
        "axes.labelcolor": NAVY, "xtick.color": NAVY, "ytick.color": NAVY,
        "axes.edgecolor": GREY, "axes.spines.top": False, "axes.spines.right": False,
        "axes.titleweight": "bold", "axes.titlesize": 11, "axes.titlelocation": "left",
        "legend.frameon": False,
    })


def bars(names, values, title, xlabel, path, color=BLUE):
    fig, ax = plt.subplots(figsize=(7.2, 0.3 * len(names) + 1.2))
    ax.barh(names, values, color=color, height=0.68)
    ax.invert_yaxis()
    ax.set(title=title, xlabel=xlabel)
    ax.bar_label(ax.containers[0], labels=[f"{v:,.0f}" for v in values], padding=4, fontsize=8.5)
    ax.margins(x=0.1)
    ax.tick_params(length=0)
    ax.xaxis.set_major_formatter("{x:,.0f}")
    save_figure(fig, path)


def main():
    style()
    with closing(sqlite3.connect(f"{AUDIT_DB.as_uri()}?mode=ro", uri=True)) as db:
        poems = pd.read_sql_query(
            """SELECT poem_id, poet_slug, title, full_url, source_name, text_kind,
                      word_count_whitespace AS words, verse_count AS lines, prose_words,
                      verse_words FROM poems""",
            db,
        )
        forms = pd.read_sql_query(
            """SELECT poem_format FROM sections WHERE section_type = 'WholePoem'
               GROUP BY poem_id HAVING COUNT(*) = 1""",
            db,
        )
    tables, figures = tables_dir(1), figures_dir(1)
    tables.mkdir(parents=True, exist_ok=True)

    def table(frame, name, **kwargs):
        frame.to_csv(tables / f"{name}.csv", **kwargs)
        print(f"\n== {name}\n{frame.to_string()}")

    # Descriptive statistics, overall and by kind of text.
    rows = []
    for kind in ["all", "verse", "mixed", "prose"]:
        part = poems if kind == "all" else poems[poems["text_kind"] == kind]
        for column in ["words", "lines"]:
            v = part[column]
            rows.append({
                "kind": kind, "measure": column, "records": len(v), "mean": round(v.mean(), 1),
                "q1": v.quantile(0.25), "median": v.median(), "q3": v.quantile(0.75),
                "p99": round(v.quantile(0.99)), "max": v.max(),
            })
    table(pd.DataFrame(rows), "descriptive_statistics", index=False)

    # Outliers by length, with two common rules.
    q1, q3 = poems["words"].quantile([0.25, 0.75])
    rules = {"Tukey (Q3 + 1.5 IQR)": q3 + 1.5 * (q3 - q1),
             "99th percentile": poems["words"].quantile(0.99)}
    outliers = pd.DataFrame(
        [{"rule": rule, "threshold_words": round(limit),
          **poems.loc[poems["words"] > limit, "text_kind"].value_counts().to_dict()}
         for rule, limit in rules.items()]
    )
    table(outliers, "length_outliers", index=False)
    longest = poems.sort_values("words", ascending=False).groupby("text_kind").head(3)
    table(longest[["text_kind", "poet_slug", "title", "words", "lines", "full_url"]],
          "longest_records", index=False)

    # Poets.
    per_poet = poems["poet_slug"].value_counts()
    groups = pd.cut(per_poet, [0, 19, 99, 299, 999, np.inf],
                    labels=["1-19", "20-99", "100-299", "300-999", "1,000+"])
    size = pd.DataFrame({"poets": groups.value_counts(sort=False),
                         "records": per_poet.groupby(groups, observed=False).sum()})
    table(size, "poet_size_groups")
    summary = pd.DataFrame({"value": {
        "poets": len(per_poet), "median_records_per_poet": per_poet.median(),
        "mean_records_per_poet": round(per_poet.mean(), 1),
        "top5_share_pct": round(100 * per_poet.head(5).sum() / len(poems), 1),
        "top20_share_pct": round(100 * per_poet.head(20).sum() / len(poems), 1),
    }})
    table(summary, "poet_summary")
    prose = poems.groupby("poet_slug")["prose_words"].sum().nlargest(5)
    table(prose.to_frame(), "prose_by_poet")

    # Digitisation sources: the same source is sometimes spelt in two ways.
    raw = poems["source_name"].fillna("(none)")
    clean = (raw.str.replace("\u0654", "", regex=False).str.replace("\u200c", " ", regex=False)
             .str.replace("ي", "ی").str.replace("ك", "ک").str.split().str.join(" "))
    table(pd.DataFrame({"raw_names": [raw.nunique()], "after_spelling_fix": [clean.nunique()]}),
          "source_names", index=False)
    table(clean.value_counts().head(8).to_frame("records"), "top_sources")

    form = forms["poem_format"].fillna("(not recorded)").value_counts()
    table(form.to_frame("records"), "poem_forms")

    # Figures.
    top = per_poet.head(15)
    bars([POET_NAMES.get(s, s) for s in top.index], top.values,
         "Records per poet: the 15 largest", "Records", figures / "report_poets.png")
    bars(list(size.index), size["poets"].values, "Poets grouped by number of records",
         "Poets", figures / "report_poet_groups.png", GOLD)
    main_forms = form.drop("(not recorded)", errors="ignore").head(6)
    bars([FORM_NAMES.get(f, f) for f in main_forms.index], main_forms.values,
         "Most common poem forms", "Records with one whole-poem section",
         figures / "report_forms.png")

    fig, axes = plt.subplots(2, 1, figsize=(7.2, 2.6))
    shares = [
        ("Records", poems["text_kind"].value_counts().reindex(["verse", "mixed", "prose"]),
         ["Verse", "Mixed", "Prose"]),
        ("Words", pd.Series([poems["verse_words"].sum(), poems["prose_words"].sum()]),
         ["Verse", "Prose"]),
    ]
    for ax, (title, values, names) in zip(axes, shares):
        left = 0
        total = len(poems) if title == "Records" else poems["words"].sum()
        colors = [NAVY, GOLD, SAND] if len(values) == 3 else [NAVY, SAND]
        for value, name, color in zip(values, names, colors):
            share = 100 * value / total
            ax.barh([0], share, left=left, color=color, label=name)
            if share > 8:
                ax.text(left + share / 2, 0, f"{name} {share:.1f}%", ha="center", va="center",
                        color="white" if color == NAVY else NAVY, fontweight="bold")
            left += share
        small = [f"{n} {100 * v / total:.1f}%" for v, n in zip(values, names) if 100 * v / total <= 8]
        ax.set_title(title)
        if small:
            ax.text(100, 0.55, "  ·  ".join(small), ha="right", fontsize=8.5)
        ax.set(xlim=(0, 100), ylim=(-0.45, 0.85))
        ax.axis("off")
    fig.tight_layout()
    save_figure(fig, figures / "report_verse_prose.png")

    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    bins = np.logspace(0, np.log10(poems["words"].max()), 55)
    for kind, color in [("verse", BLUE), ("mixed", GOLD), ("prose", NAVY)]:
        v = poems.loc[(poems["text_kind"] == kind) & (poems["words"] > 0), "words"]
        ax.hist(v, bins=bins, histtype="step", linewidth=1.8, color=color,
                label=f"{kind.title()} (median {v.median():,.0f})")
    ax.set(xscale="log", yscale="log", title="Length of records by kind of text",
           xlabel="Words (log scale)", ylabel="Records (log scale)")
    ax.legend()
    save_figure(fig, figures / "report_length.png")

    levels = pd.read_csv(tables / "metadata_levels.csv", encoding="utf-8-sig")
    counts = levels.pivot(index="field", columns="level", values="poems").loc[["metre", "rhyme"]]
    share = 100 * counts[["poem", "section", "none"]] / len(poems)
    fig, ax = plt.subplots(figsize=(7.2, 2.1))
    left = np.zeros(2)
    for level, label, color in [("poem", "On the poem", NAVY), ("section", "Only on a section", GOLD),
                                ("none", "Nowhere", SAND)]:
        ax.barh(["Metre", "Rhyme"], share[level], left=left, color=color, label=label, height=0.6)
        for i, value in enumerate(share[level]):
            if value > 8:
                ax.text(left[i] + value / 2, i, f"{value:.1f}%", ha="center", va="center",
                        color="white" if color == NAVY else NAVY, fontsize=9)
        left += share[level].to_numpy()
    ax.invert_yaxis()
    ax.set(xlim=(0, 100), xlabel="Share of all records (%)")
    ax.set_title("Where metre and rhyme are recorded", pad=24)
    ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1), fontsize=8.5)
    ax.tick_params(length=0)
    save_figure(fig, figures / "report_metadata.png")


if __name__ == "__main__":
    main()
