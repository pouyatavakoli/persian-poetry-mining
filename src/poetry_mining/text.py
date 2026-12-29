"""Turn raw verse text into comparable text.

This is stricter than poetry_mining.audit.text, which keeps punctuation and spelling as they are.
"""

import re
import textwrap
import unicodedata
from collections import Counter
from collections.abc import Container, Iterable
from functools import cache
from importlib.resources import files

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.patches import Patch

ALPHABET = "آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی"

ZERO_WIDTH_NON_JOINER = "\u200c"

# Letters typed in more than one way, with the form that is kept.
SAME_LETTER = str.maketrans(
    {
        "ي": "ی",
        "ى": "ی",
        "ك": "ک",
        "أ": "ا",
        "إ": "ا",
        "ٱ": "ا",
        "ؤ": "و",
        "ئ": "ی",
        "ۀ": "ه",
        "ة": "ه",
        "ء": None,
    }
)

DIACRITICS_AND_TATWEEL = re.compile("[\u064b-\u065f\u0670\u0640]")
NOT_A_LETTER = re.compile(f"[^{ALPHABET}\n]")
SPACES = re.compile(" +")


def clean_text(text: str) -> str:
    """Return only the 33 Persian letters, single spaces and the original line breaks (\\n).

    Different spellings of a letter, diacritics, punctuation, digits and invisible characters are
    evened out, so that a line looks the same whoever typed it. Cleaning twice changes nothing.

    Words are never joined or split by meaning: "میروم" typed as one word still differs from
    "می روم", which is also what "می\\u200cروم" becomes.
    """
    text = unicodedata.normalize("NFKC", text)
    text = DIACRITICS_AND_TATWEEL.sub("", text)
    text = text.translate(SAME_LETTER)
    text = text.replace(ZERO_WIDTH_NON_JOINER, " ")
    text = "".join(character for character in text if unicodedata.category(character) != "Cf")
    text = NOT_A_LETTER.sub(" ", text)
    return "\n".join(SPACES.sub(" ", line).strip() for line in text.split("\n"))


def tokenize(text: str) -> list[str]:
    """Clean the text, then split it into words."""
    return clean_text(text).split()


@cache
def _function_words() -> frozenset[str]:
    file = files("poetry_mining") / "resources" / "function_words.txt"
    lines = (line.strip() for line in file.read_text(encoding="utf-8").splitlines())
    return frozenset(line for line in lines if line and not line.startswith("#"))


def load_function_words() -> set[str]:
    """Return the project's list of grammatical words, from resources/function_words.txt."""
    return set(_function_words())


def split_words(tokens: list[str]) -> tuple[list[str], list[str]]:
    """Separate function words from content words, each in their original order."""
    function_words = _function_words()
    return (
        [token for token in tokens if token in function_words],
        [token for token in tokens if token not in function_words],
    )


TYPING_MEASURE_KEYS = (
    "zwnj",
    "diacritics",
    "punctuation",
    "yeh_hamza",
    "waw_hamza",
    "alef_hamza",
    "heh_hamza",
)

MI_PREFIX = "می"


def typing_measures(text: str) -> dict[str, float]:
    """Return typing marks per 100 whitespace-separated words (text.split()).

    Counts zero-width non-joiners (U+200C), diacritics (U+064B to U+065F and U+0670),
    punctuation (Unicode categories starting with "P"), and each of ئ, ؤ, أ and ۀ.
    Text with no words returns 0.0 for every key.
    """
    words = len(text.split())
    if not words:
        return dict.fromkeys(TYPING_MEASURE_KEYS, 0.0)
    counts = Counter(text)
    marks = {
        "zwnj": counts[ZERO_WIDTH_NON_JOINER],
        "diacritics": sum(
            n for ch, n in counts.items() if "\u064b" <= ch <= "\u065f" or ch == "\u0670"
        ),
        "punctuation": sum(
            n for ch, n in counts.items() if unicodedata.category(ch).startswith("P")
        ),
        "yeh_hamza": counts["ئ"],
        "waw_hamza": counts["ؤ"],
        "alef_hamza": counts["أ"],
        "heh_hamza": counts["ۀ"],
    }
    return {key: marks[key] * 100.0 / words for key in TYPING_MEASURE_KEYS}


def mi_remainders(texts: Iterable[str]) -> set[str]:
    """Return words that occur right after a separate "می" in any of the given clean texts.

    Each text is split on whitespace within itself, so nothing is paired across two poems.
    """
    remainders: set[str] = set()
    for text in texts:
        words = text.split()
        remainders.update(after for before, after in zip(words, words[1:]) if before == MI_PREFIX)
    return remainders


def mi_measures(text: str, remainders: Container[str]) -> dict[str, float]:
    """Return separate and seemingly joined uses of the prefix "می" per 100 words of clean text.

    A word counts as separate when it is exactly "می". It counts as joined when it starts with
    "می", is longer than "می" and the rest of the word is in remainders. Text with no words
    returns 0.0 for both keys.
    """
    words = text.split()
    count = len(words)
    if not count:
        return {"mi_separate": 0.0, "mi_joined": 0.0}
    separate = 0
    joined = 0
    for word in words:
        if word == MI_PREFIX:
            separate += 1
        elif word.startswith(MI_PREFIX) and word[len(MI_PREFIX) :] in remainders:
            joined += 1
    return {"mi_separate": 100.0 * separate / count, "mi_joined": 100.0 * joined / count}


MI_MEASURE_KEYS = ("mi_separate", "mi_joined")

ALL_TYPING_MEASURES = (*TYPING_MEASURE_KEYS, *MI_MEASURE_KEYS)

TYPING_TABLE_COLUMNS = [
    "poet_slug",
    "source_name",
    *TYPING_MEASURE_KEYS,
    *MI_MEASURE_KEYS,
]

OTHER_SOURCE = "Other"
TOP_MEASURES = 3

MEASURE_LABELS = {
    "zwnj": "Zero-width non-joiner",
    "diacritics": "Diacritics",
    "punctuation": "Punctuation",
    "yeh_hamza": "Yeh with hamza",
    "waw_hamza": "Waw with hamza",
    "alef_hamza": "Alef with hamza",
    "heh_hamza": "Heh with hamza",
    "mi_separate": "Separate 'mi' prefix",
    "mi_joined": "Joined 'mi' prefix",
}

# Latin legend labels because matplotlib does not shape Persian script without extra
# libraries. Original Persian source_name strings are kept in every CSV table.
SOURCE_LABELS = {
    "ویکی\u200cدرج": "Viki-darj",
    "چکامه": "Chakameh",
    "پروژهٔ بازبینی OCR": "OCR review project",
    "الف. رسته": "A. Rasteh",
    "کتابخانه تصوف": "Sufi Library",
}

GROUP_COLORS = {
    "Viki-darj": "#2f6690",
    "Chakameh": "#c99a3f",
    "OCR review project": "#4d908e",
    "A. Rasteh": "#b56576",
    "Sufi Library": "#6a994e",
}
FALLBACK_GROUP_COLORS = ["#6c5b7b", "#355c7d", "#c06c84", "#f67280"]
OTHER_COLOR = "#b8c0cc"
FONT_FAMILY = "DejaVu Sans"


def source_label(source_name: str) -> str:
    """Return a Latin legend label for a named source group, or Other for Other."""
    if source_name == OTHER_SOURCE:
        return OTHER_SOURCE
    return SOURCE_LABELS.get(source_name, source_name)


def _poet_source_mode(sources: pd.Series) -> str:
    # mode() sorts tied values, so the alphabetically first source wins a tie.
    return sources.mode().iloc[0]


def poet_typing_table(candidates: pd.DataFrame) -> pd.DataFrame:
    """Build the per-poet typing table from candidate ghazals.

    Columns: poet_slug, source_name (each poet's most frequent source_name), the seven
    typing_measures on all of that poet's text_raw, and mi_separate / mi_joined on all of
    that poet's text_clean. Poet texts are joined with "\\n" before measuring, and rates
    are per 100 words over all of that poet's words (not an average of poem rates).
    """
    remainders = mi_remainders(candidates["text_clean"])
    rows = []
    for slug, group in candidates.groupby("poet_slug", sort=True):
        raw_text = "\n".join(group["text_raw"])
        clean_text = "\n".join(group["text_clean"])
        rows.append(
            {
                "poet_slug": slug,
                "source_name": _poet_source_mode(group["source_name"]),
                **typing_measures(raw_text),
                **mi_measures(clean_text, remainders),
            }
        )
    return pd.DataFrame(rows, columns=TYPING_TABLE_COLUMNS)


def poet_clean_measures(candidates: pd.DataFrame) -> pd.DataFrame:
    """Return typing_measures computed on each poet's joined text_clean.

    Used to verify what text cleaning removes; all seven values are expected to be 0.
    """
    rows = []
    for slug, group in candidates.groupby("poet_slug", sort=True):
        clean_text = "\n".join(group["text_clean"])
        rows.append({"poet_slug": slug, **typing_measures(clean_text)})
    return pd.DataFrame(rows, columns=["poet_slug", *TYPING_MEASURE_KEYS])


def select_top_measures(table: pd.DataFrame, n: int = TOP_MEASURES) -> list[str]:
    """Return the n measures that differ most across poets (largest sample std first).

    Standard deviation is computed over poets on each measure's own text (text_raw for
    the seven marks, text_clean for mi_separate and mi_joined). Ties are broken by the
    order of ALL_TYPING_MEASURES.
    """
    if not 1 <= n <= len(ALL_TYPING_MEASURES):
        raise ValueError(f"n must be between 1 and {len(ALL_TYPING_MEASURES)}, got {n}")
    order = {name: i for i, name in enumerate(ALL_TYPING_MEASURES)}
    ranked = sorted(ALL_TYPING_MEASURES, key=lambda m: (-float(table[m].std()), order[m]))
    return ranked[:n]


def measure_summary_table(
    table: pd.DataFrame, clean_table: pd.DataFrame, selected: list[str]
) -> pd.DataFrame:
    """Summarise each of the nine measures across poets.

    mean, std (sample std), min, median, max, range and iqr are computed on measured_on
    (text_raw for the seven marks, text_clean for mi_*). clean_mean and clean_max give the
    mean and maximum on text_clean (equal to mean and max for mi_*). poets_with_zero counts
    poets with value 0 on measured_on. std_rank is 1 for the largest std; selected marks
    the measures chosen for the figure.
    """
    stds = {m: float(table[m].std()) for m in ALL_TYPING_MEASURES}
    order = {name: i for i, name in enumerate(ALL_TYPING_MEASURES)}
    ranked = sorted(ALL_TYPING_MEASURES, key=lambda m: (-stds[m], order[m]))
    std_rank = {m: rank for rank, m in enumerate(ranked, start=1)}

    clean_indexed = clean_table.set_index("poet_slug")
    rows = []
    for measure in ALL_TYPING_MEASURES:
        values = table[measure]
        is_mark = measure in TYPING_MEASURE_KEYS
        on_clean = (
            clean_indexed.loc[table["poet_slug"], measure].to_numpy(dtype=float)
            if is_mark
            else values.to_numpy(dtype=float)
        )
        rows.append(
            {
                "measure": measure,
                "measured_on": "text_raw" if is_mark else "text_clean",
                "mean": float(values.mean()),
                "std": stds[measure],
                "std_rank": std_rank[measure],
                "min": float(values.min()),
                "median": float(values.median()),
                "max": float(values.max()),
                "range": float(values.max() - values.min()),
                "iqr": float(values.quantile(0.75) - values.quantile(0.25)),
                "clean_mean": float(np.mean(on_clean)) if len(on_clean) else 0.0,
                "clean_max": float(np.max(on_clean)) if len(on_clean) else 0.0,
                "poets_with_zero": int((values == 0).sum()),
                "selected": measure in selected,
            }
        )
    return pd.DataFrame(rows)


def chart_groups_for_poets(candidates: pd.DataFrame, table: pd.DataFrame) -> pd.Series:
    """Return the chart group of each poet, indexed by poet_slug.

    Each poet starts with their most frequent source_name (the source_name column of
    table). Sources that appear in the ghazals of only one poet in candidates are grouped
    into "Other", the same definition of a single-poet source reported in the notes.
    """
    poets_per_source = candidates.groupby("source_name")["poet_slug"].nunique()
    main_source = pd.Series(
        table["source_name"].to_numpy(), index=table["poet_slug"], name="chart_group"
    )
    return main_source.where(main_source.map(poets_per_source) > 1, OTHER_SOURCE)


def source_summary_table(candidates: pd.DataFrame, table: pd.DataFrame) -> pd.DataFrame:
    """One row per raw source_name with poet, ghazal and main-source counts and chart group."""
    columns = [
        "source_name",
        "chart_group",
        "chart_label",
        "poets",
        "ghazals",
        "ghazal_percent",
        "main_source_poets",
    ]
    if candidates.empty:
        return pd.DataFrame(columns=columns)

    main_counts = table["source_name"].value_counts()
    sources = (
        candidates.groupby("source_name")
        .agg(poets=("poet_slug", "nunique"), ghazals=("poet_slug", "size"))
        .reset_index()
    )
    sources["ghazal_percent"] = 100.0 * sources["ghazals"] / len(candidates)
    sources["main_source_poets"] = sources["source_name"].map(main_counts).fillna(0).astype(int)
    sources["chart_group"] = sources["source_name"].where(
        sources["poets"] > 1, OTHER_SOURCE
    )
    sources["chart_label"] = [source_label(g) for g in sources["chart_group"]]
    sources = sources[columns].sort_values(
        ["ghazals", "source_name"], ascending=[False, True], ignore_index=True
    )
    return sources


def poet_source_breakdown(candidates: pd.DataFrame) -> pd.DataFrame:
    """One row per (poet_slug, source_name) with ghazal count and share of that poet."""
    counts = (
        candidates.groupby(["poet_slug", "source_name"], sort=True)
        .size()
        .reset_index(name="ghazals")
    )
    totals = counts.groupby("poet_slug")["ghazals"].transform("sum")
    counts["percent_of_poet"] = 100.0 * counts["ghazals"] / totals
    return counts.sort_values(
        ["poet_slug", "ghazals", "source_name"],
        ascending=[True, False, True],
        ignore_index=True,
    )


def chart_group_summary_table(
    table: pd.DataFrame, chart_groups: pd.Series
) -> pd.DataFrame:
    """Mean, min and max of every measure within each chart group (by poet)."""
    labelled = table.copy()
    labelled["chart_group"] = labelled["poet_slug"].map(chart_groups)

    rows = []
    for group, sub in labelled.groupby("chart_group", sort=False):
        label = source_label(group)
        row = {"chart_group": group, "chart_label": label, "poets": len(sub)}
        for measure in ALL_TYPING_MEASURES:
            row[f"{measure}_mean"] = float(sub[measure].mean())
            row[f"{measure}_min"] = float(sub[measure].min())
            row[f"{measure}_max"] = float(sub[measure].max())
        rows.append(row)

    result = pd.DataFrame(rows)
    if not result.empty:
        result = result.sort_values(
            ["poets", "chart_label"], ascending=[False, True], ignore_index=True
        )
    return result


def summary_counts(
    candidates: pd.DataFrame, table: pd.DataFrame, chart_groups: pd.Series
) -> pd.DataFrame:
    """Return corpus, source and mi-token summary numbers as (measure, value) rows."""

    def spelling_key(name: str) -> str:
        # Same normalisation of source names as Phase 1 (01_report_statistics.py).
        cleaned = name.replace("\u0654", "").replace("\u200c", " ")
        cleaned = cleaned.replace("ي", "ی").replace("ك", "ک")
        return " ".join(cleaned.split())

    remainders = mi_remainders(candidates["text_clean"])
    sources_per_poet = candidates.groupby("poet_slug")["source_name"].nunique()
    poets_per_source = candidates.groupby("source_name")["poet_slug"].nunique()
    main_counts = table["source_name"].value_counts()

    unified = candidates["source_name"].map(spelling_key)
    unified_poets_per_source = candidates.assign(u=unified).groupby("u")["poet_slug"].nunique()
    main_shares = candidates.groupby("poet_slug")["source_name"].value_counts(normalize=True)
    min_main_share = (
        float(main_shares.groupby("poet_slug").max().min() * 100.0) if not main_shares.empty else 0.0
    )

    clean_words = 0
    mi_exact = 0
    mi_joined = 0
    for text in candidates["text_clean"]:
        for word in text.split():
            clean_words += 1
            if word == MI_PREFIX:
                mi_exact += 1
            elif word.startswith(MI_PREFIX) and word[len(MI_PREFIX) :] in remainders:
                mi_joined += 1

    rows = [
        ("ghazals", len(candidates)),
        ("poets", len(table)),
        ("sources", candidates["source_name"].nunique()),
        ("poets_with_one_source", int((sources_per_poet == 1).sum())),
        ("poets_with_multiple_sources", int((sources_per_poet > 1).sum())),
        ("sources_with_one_poet", int((poets_per_source == 1).sum())),
        ("sources_with_multiple_poets", int((poets_per_source > 1).sum())),
        ("main_sources", int(table["source_name"].nunique())),
        ("sources_with_one_main_poet", int((main_counts == 1).sum())),
        ("chart_groups", int(chart_groups.nunique())),
        ("sources_grouped_as_other", int((poets_per_source == 1).sum())),
        ("poets_in_other_chart_group", int((chart_groups == OTHER_SOURCE).sum())),
        ("min_main_source_share_percent", min_main_share),
        ("sources_spelling_unified", int(unified.nunique())),
        (
            "sources_with_one_poet_spelling_unified",
            int((unified_poets_per_source == 1).sum()),
        ),
        ("clean_words", clean_words),
        ("mi_exact_count", mi_exact),
        ("mi_joined_token_count", mi_joined),
        ("mi_remainder_vocabulary_size", len(remainders)),
    ]
    return pd.DataFrame(
        [
            (name, str(int(value)) if isinstance(value, int) else repr(value))
            for name, value in rows
        ],
        columns=["measure", "value"],
    )


def mi_joined_top_tokens(candidates: pd.DataFrame, n: int = 15) -> pd.DataFrame:
    """Return the n most frequent tokens counted as joined 'می' across all text_clean."""
    remainders = mi_remainders(candidates["text_clean"])
    counts: Counter[str] = Counter()
    for text in candidates["text_clean"]:
        for word in text.split():
            if (
                word != MI_PREFIX
                and word.startswith(MI_PREFIX)
                and word[len(MI_PREFIX) :] in remainders
            ):
                counts[word] += 1
    total = sum(counts.values())
    top = counts.most_common(n)
    rows = [
        {
            "rank": rank,
            "token": token,
            "count": count,
            "percent_of_joined": 100.0 * count / total if total else 0.0,
        }
        for rank, (token, count) in enumerate(top, start=1)
    ]
    return pd.DataFrame(rows, columns=["rank", "token", "count", "percent_of_joined"])


def plot_typing_habits(
    table: pd.DataFrame,
    chart_groups: pd.Series,
    selected: list[str],
    measures_table: pd.DataFrame,
    ghazals_total: int,
) -> Figure:
    """Draw poets coloured by chart group for the selected measures (side-by-side bars)."""
    labelled = table.copy()
    labelled["chart_group"] = labelled["poet_slug"].map(chart_groups)
    sizes = labelled["chart_group"].value_counts()

    candidate_groups = [g for g in sizes.index if g != OTHER_SOURCE]
    named_groups = sorted(
        candidate_groups, key=lambda g: (-int(sizes[g]), source_label(g))
    )
    group_order = named_groups + ([OTHER_SOURCE] if sizes.get(OTHER_SOURCE, 0) else [])

    fallback_iter = iter(FALLBACK_GROUP_COLORS)
    group_colors = {}
    for group in group_order:
        if group == OTHER_SOURCE:
            group_colors[group] = OTHER_COLOR
        else:
            label = source_label(group)
            group_colors[group] = GROUP_COLORS.get(label) or next(
                fallback_iter, "#6c5b7b"
            )

    group_rank = {g: i for i, g in enumerate(group_order)}
    order_column = selected[0] if selected else "zwnj"
    ordered = (
        labelled.assign(_rank=labelled["chart_group"].map(group_rank))
        .sort_values(["_rank", order_column, "poet_slug"], ascending=[True, False, True])
        .reset_index(drop=True)
    )
    bar_colors = [group_colors[g] for g in ordered["chart_group"]]
    y = np.arange(len(ordered))
    measure_index = measures_table.set_index("measure")
    std_map = measure_index["std"].to_dict()
    on_text_map = measure_index["measured_on"].to_dict()

    with plt.rc_context({"font.family": FONT_FAMILY, "font.size": 10}):
        fig, axes = plt.subplots(1, len(selected), sharey=True, figsize=(16, 18.5))
        axes = np.atleast_1d(axes)

        boundaries = []
        running = 0
        for g in group_order[:-1]:
            running += int(sizes[g])
            boundaries.append(running - 0.5)

        for ax, measure in zip(axes, selected):
            ax.barh(y, ordered[measure].to_numpy(dtype=float), color=bar_colors, height=0.78)
            max_value = float(ordered[measure].max()) if len(ordered) else 0.0
            ax.set_xlim(0.0, (max_value if max_value > 0 else 1.0) * 1.08)
            ax.set_ylim(len(ordered) - 0.5, -0.5)
            ax.grid(axis="x", color="#dce3ea", linewidth=0.7, alpha=0.9)
            ax.set_axisbelow(True)
            for spine in ("top", "right"):
                ax.spines[spine].set_visible(False)
            for boundary in boundaries:
                ax.axhline(boundary, color="#7f8c99", linestyle="--", linewidth=0.6, alpha=0.7)
            ax.tick_params(axis="x", labelsize=9.5)
            ax.set_xlabel(
                f"{measure} per 100 words ({on_text_map[measure]})", fontsize=10
            )
            ax.set_title(
                f"{MEASURE_LABELS[measure]}\nstd across poets = {std_map[measure]:.2f}",
                fontsize=11.5,
                fontweight="bold",
                pad=12,
            )

        axes[0].set_yticks(y)
        axes[0].set_yticklabels(ordered["poet_slug"], fontsize=7.5)
        axes[0].tick_params(axis="y", length=0)
        for ax in axes[1:]:
            ax.tick_params(axis="y", labelleft=False, length=0)
        axes[0].set_ylabel("Poet (poet_slug, grouped by most frequent source)", fontsize=10.5)

        handles = []
        for g in group_order:
            count = int(sizes[g])
            noun = "poet" if count == 1 else "poets"
            if g == OTHER_SOURCE:
                legend_text = f"{OTHER_SOURCE} (1-poet sources, {count} {noun})"
            else:
                legend_text = f"{source_label(g)} ({count} {noun})"
            handles.append(Patch(facecolor=group_colors[g], label=legend_text))

        fig.suptitle(
            "Typing habits of candidate ghazals by poet and digitisation source",
            fontsize=16,
            fontweight="bold",
            y=0.988,
        )
        fig.text(
            0.5,
            0.966,
            "Counts per 100 words over all candidate ghazals of each poet (text_raw for the "
            "seven typing marks, text_clean for mi measures); colour = poet's most frequent source",
            ha="center",
            va="top",
            fontsize=10.5,
        )

        legend = fig.legend(
            handles=handles,
            loc="upper center",
            bbox_to_anchor=(0.5, 0.948),
            ncol=len(handles),
            frameon=False,
            fontsize=10,
            columnspacing=1.6,
            handlelength=1.4,
        )

        fig.subplots_adjust(left=0.105, right=0.985, top=0.88, bottom=0.115, wspace=0.08)

        other_count = int(sizes.get(OTHER_SOURCE, 0))
        paragraphs = [
            (
                f"What is counted: each bar is one poet's rate per 100 whitespace-separated "
                f"words (text.split()) across all of that poet's text in the {ghazals_total:,} "
                f"candidate ghazals ({len(labelled)} poets). Per-poet values: "
                "tables/typing_habits.csv."
            ),
            (
                f"Panels: the {len(selected)} measures that differ most across poets, ranked by "
                f"standard deviation among all {len(ALL_TYPING_MEASURES)} measures "
                f"({len(TYPING_MEASURE_KEYS)} raw typing marks on text_raw plus mi_separate and "
                "mi_joined on text_clean). Dashed lines separate source groups; within a group "
                f"poets are ordered by {order_column} descending."
            ),
            (
                f"Grouping: each poet has their most frequent source_name; sources that appear "
                f"in the ghazals of only one poet in the whole corpus are grouped as Other "
                f"({other_count} poets here). Source and poet counts: "
                "tables/typing_habits_sources.csv and typing_habits_summary.csv."
            ),
            (
                "Legend labels are Latin names for readability (matplotlib does not shape "
                "Persian script without extra libraries); original Persian source_name strings "
                "for every label are in tables/typing_habits_sources.csv and "
                "notes/typing_habits.md."
            ),
            (
                "Cleaning check: all seven typing marks on text_raw become 0 on text_clean "
                "(tables/typing_habits_measures.csv), but spacing of the prefix mi "
                "(mi_separate and mi_joined on text_clean) still varies (notes/typing_habits.md)."
            ),
        ]
        note_text = "\n\n".join(textwrap.fill(p, width=165) for p in paragraphs)
        note_artist = fig.text(
            0.015, 0.012, note_text, fontsize=9, va="bottom", ha="left", linespacing=1.4
        )

        # Fit the axes (including titles and x labels) between the legend and caption.
        fig.subplots_adjust(left=0.105, right=0.985, top=0.84, bottom=0.14, wspace=0.08)
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        fig_height = fig.bbox.height

        legend_bottom_px = legend.get_window_extent(renderer).y0
        note_top_px = note_artist.get_window_extent(renderer).y1

        titles_top_px = max(ax.title.get_window_extent(renderer).y1 for ax in axes)
        top = 0.84 + ((legend_bottom_px - 18.0) - titles_top_px) / fig_height
        xlabels_bottom_px = min(ax.xaxis.label.get_window_extent(renderer).y0 for ax in axes)
        bottom = 0.14 + ((note_top_px + 18.0) - xlabels_bottom_px) / fig_height

        fig.subplots_adjust(top=min(top, 0.86), bottom=max(bottom, 0.05), wspace=0.08)
        fig.canvas.draw()
        return fig
