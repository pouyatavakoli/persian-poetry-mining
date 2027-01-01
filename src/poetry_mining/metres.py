"""Metre names, per-form/per-poet metre shares, Cramér's V and metre charts.

All functions take DataFrames (and a metre ID -> name mapping) so they can be tested on
small synthetic data. Missing or unmapped metre IDs are kept as the label "unknown", never
dropped silently. "Top N metres" always ranks named metres (excluding "unknown"); shares of
each poet's ghazals use all of that poet's ghazals as the denominator, including "unknown".
"""

from __future__ import annotations

import json
import textwrap
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from pandas.errors import MergeError
from scipy.stats import chi2_contingency

UNKNOWN_METRE = "unknown"
TOP_METRES = 15
HEATMAP_METRES = 12

BAR_COLOR = "#355C7D"
HEATMAP_CMAP = "YlGnBu"
FONT_FAMILY = "DejaVu Sans"


def metre_name_map(records: Iterable[Mapping[str, object]]) -> dict[int, str]:
    """Build an {Id: Rhythm} mapping from records like those in metres.json.

    Raises ValueError for missing/invalid IDs or duplicate IDs. Blank or null Rhythm names
    are left out of the mapping so poems with those IDs fall back to "unknown".
    """
    names: dict[int, str] = {}
    seen_ids: set[int] = set()
    for record in records:
        if "Id" not in record:
            raise ValueError(f"Metre record has no 'Id': {record!r}")
        raw_id = record["Id"]
        try:
            number = float(raw_id)  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid metre Id {raw_id!r}") from exc
        if np.isnan(number) or number != int(number):
            raise ValueError(f"Invalid metre Id {raw_id!r}")
        metre_id = int(number)
        if metre_id in seen_ids:
            raise ValueError(f"Duplicate metre Id {metre_id} in metre names")
        seen_ids.add(metre_id)

        rhythm = record.get("Rhythm")
        text = "" if rhythm is None else str(rhythm).strip()
        if text:
            names[metre_id] = text
    return names


def read_metre_names(path: Path) -> dict[int, str]:
    """Read metres.json (UTF-8, optional BOM) into a metre ID -> name dict."""
    records = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(records, list):
        raise ValueError(f"Expected a JSON list of metres in {path}")
    return metre_name_map(records)


def _clean_labels(values: pd.Series) -> pd.Series:
    """Turn a metre label column into plain strings, mapping null/blank to 'unknown'."""
    text = values.astype("string").str.strip()
    text = text.replace("", pd.NA).fillna(UNKNOWN_METRE)
    return text.astype(object)


def add_metre_names(
    poems: pd.DataFrame,
    names: Mapping[int, str],
    metre_id_col: str = "metre_id",
    output_col: str = "metre",
) -> pd.DataFrame:
    """Copy of poems with a metre-name column joined by metre_id.

    Null, non-integer, unmapped metre_ids and blank names become UNKNOWN_METRE ("unknown").
    Row order and row count are unchanged (mapping, never a multiplying merge).
    """
    numbers = pd.to_numeric(poems[metre_id_col], errors="coerce").to_numpy(
        dtype="float64", na_value=np.nan
    )
    mapped: list[str] = []
    for value in numbers:
        if np.isnan(value) or value != int(value):
            mapped.append(UNKNOWN_METRE)
            continue
        label = names.get(int(value), "")
        label = label.strip() if isinstance(label, str) else ""
        mapped.append(label if label else UNKNOWN_METRE)

    result = poems.copy()
    result[output_col] = pd.Series(mapped, index=poems.index, dtype=object)
    return result


def short_metre_name(name: str) -> str:
    """Return the parenthesised metre name at the end of a Rhythm string, or the string itself."""
    text = str(name).strip()
    if text.endswith(")") and "(" in text:
        inner = text[text.rfind("(") + 1 : -1].strip()
        if inner:
            return inner
    return text


def _count_table(labels: pd.Series, exclude_unknown: bool = False) -> pd.DataFrame:
    """Counts and percentages sorted by poems descending, then label ascending."""
    counts = labels.value_counts().rename_axis("metre").reset_index(name="poems")
    if exclude_unknown:
        counts = counts[counts["metre"] != UNKNOWN_METRE]
    counts = counts.sort_values(["poems", "metre"], ascending=[False, True], kind="mergesort")
    return counts.reset_index(drop=True)


def metre_counts(poems: pd.DataFrame, metre_col: str = "metre") -> pd.DataFrame:
    """All metre labels (including 'unknown') with poems and percent of all rows in poems."""
    labels = _clean_labels(poems[metre_col])
    counts = _count_table(labels)
    total = len(poems)
    counts["percent"] = (100.0 * counts["poems"] / total) if total else 0.0
    return counts


def top_named_metres(
    poems: pd.DataFrame,
    n: int = TOP_METRES,
    metre_col: str = "metre",
    names: Mapping[int, str] | None = None,
) -> pd.DataFrame:
    """The n most common named metres (excluding 'unknown').

    Returns columns metre_code (M01..), metre_id (nullable Int64 if unknown in names),
    metre, short_name, poems, percent (of all poems incl. unknown-metre poems) and
    percent_known (of poems with a named metre). Fewer than n rows are returned if poems
    contains fewer than n distinct named metres.
    """
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    labels = _clean_labels(poems[metre_col])
    counts = _count_table(labels, exclude_unknown=True).head(n)

    known_total = int((labels != UNKNOWN_METRE).sum())
    all_total = len(poems)
    reverse_ids: dict[str, int] = {}
    for metre_id, metre_name in (names or {}).items():
        reverse_ids.setdefault(metre_name, int(metre_id))

    rows = []
    for rank, row in enumerate(counts.itertuples(index=False), start=1):
        metre_id = reverse_ids.get(row.metre)
        rows.append(
            {
                "metre_code": f"M{rank:02d}",
                "metre_id": metre_id,
                "metre": row.metre,
                "short_name": short_metre_name(row.metre),
                "poems": int(row.poems),
                "percent": (100.0 * row.poems / all_total) if all_total else 0.0,
                "percent_known": (100.0 * row.poems / known_total) if known_total else 0.0,
            }
        )
    result = pd.DataFrame(
        rows,
        columns=[
            "metre_code",
            "metre_id",
            "metre",
            "short_name",
            "poems",
            "percent",
            "percent_known",
        ],
    )
    result["metre_id"] = result["metre_id"].astype("Int64")
    result["poems"] = result["poems"].astype("int64")
    return result


def poet_death_order(
    poems: pd.DataFrame, poets: pd.DataFrame, poet_col: str = "poet_slug"
) -> pd.DataFrame:
    """Distinct poets in poems ordered by death_year ascending (ties by poet_slug).

    Missing, zero or non-numeric death years go last (poet_slug breaks ties among them).
    Poets missing from poets still appear, with death_year = pd.NA, rather than being
    silently dropped. Raises ValueError if poets has duplicate poet_slug values.
    """
    if "poet" in poems.columns:
        left = poems[[poet_col, "poet"]].drop_duplicates(subset=[poet_col]).copy()
    else:
        left = poems[[poet_col]].drop_duplicates().copy()
        left["poet"] = left[poet_col]

    extra_cols = ["death_year"] + (["date_confirmed"] if "date_confirmed" in poets.columns else [])
    right = poets[[poet_col] + extra_cols]
    try:
        merged = left.merge(right, on=poet_col, how="left", validate="one_to_one")
    except MergeError as exc:
        raise ValueError(f"Duplicate {poet_col} values in poets table: {exc}") from exc

    years = pd.to_numeric(merged["death_year"], errors="coerce")
    years = years.where(years > 0)
    merged["death_year"] = years.astype("Int64")
    merged["_slug_key"] = merged[poet_col].astype(str)
    merged = merged.sort_values(
        ["death_year", "_slug_key"], ascending=[True, True], na_position="last", kind="mergesort"
    ).reset_index(drop=True)

    columns = [poet_col, "poet", "death_year"] + (
        ["date_confirmed"] if "date_confirmed" in poets.columns else []
    )
    return merged[columns]


def poet_metre_counts(
    poems: pd.DataFrame,
    poet_order: Sequence[str],
    metres: Sequence[str],
    metre_col: str = "metre",
    poet_col: str = "poet_slug",
) -> pd.DataFrame:
    """Counts for exactly poet_order rows and metres columns (absent combinations = 0)."""
    labels = _clean_labels(poems[metre_col])
    table = pd.crosstab(poems[poet_col], labels)
    ordered = table.reindex(index=list(poet_order), columns=list(metres), fill_value=0)
    return ordered.fillna(0).astype("int64").rename_axis(index=poet_col, columns=metre_col)


def poet_metre_shares(
    poems: pd.DataFrame,
    poet_order: Sequence[str],
    metres: Sequence[str],
    metre_col: str = "metre",
    poet_col: str = "poet_slug",
    denominator: str = "all",
) -> pd.DataFrame:
    """Each cell = poet's poems in this metre divided by the poet's total poems.

    denominator="all" (default) uses all of the poet's poems (including 'unknown' and
    metres outside `metres`), so a row of `metres` columns sums to at most 1.
    denominator="known" uses only the poet's poems with a named metre.
    Poets with zero poems in the chosen denominator get shares of 0.0.
    """
    if denominator not in {"all", "known"}:
        raise ValueError(f"denominator must be 'all' or 'known', got {denominator!r}")

    labels = _clean_labels(poems[metre_col])
    counts = poet_metre_counts(poems, poet_order, metres, metre_col, poet_col)
    if denominator == "all":
        totals = poems.groupby(poet_col).size()
    else:
        totals = poems.loc[labels.to_numpy() != UNKNOWN_METRE].groupby(poet_col).size()
    totals = totals.reindex(list(poet_order)).fillna(0)
    shares = counts.div(totals.replace(0, np.nan), axis=0).fillna(0.0)
    return shares.rename_axis(index=poet_col, columns=metre_col)


def poet_metre_long_table(
    poems: pd.DataFrame,
    poet_order: pd.DataFrame,
    top: pd.DataFrame,
    metre_col: str = "metre",
    poet_col: str = "poet_slug",
) -> pd.DataFrame:
    """Long table of every heatmap cell: one row per (poet in poet_order) x (metre in top).

    Columns: poet_slug, poet, death_year, metre_code, metre_id, metre, poems, poet_poems,
    share. `share` is unrounded and equals poems / poet_poems where poet_poems is all of the
    poet's rows in `poems` (including 'unknown' and metres outside `top`). Row order follows
    poet_order rows first, then top rows (M01, M02, ...).
    """
    slugs = list(poet_order[poet_col])
    metre_names = list(top[metre_col])
    counts = poet_metre_counts(poems, slugs, metre_names, metre_col=metre_col, poet_col=poet_col)
    shares = poet_metre_shares(
        poems, slugs, metre_names, metre_col=metre_col, poet_col=poet_col, denominator="all"
    )

    combined = pd.concat(
        [counts.stack().rename("poems"), shares.stack().rename("share")], axis=1
    ).reset_index()
    combined = combined.merge(
        top[["metre_code", "metre_id", metre_col]],
        on=metre_col,
        how="left",
        validate="many_to_one",
    ).merge(
        poet_order[[poet_col, "poet", "death_year"]],
        on=poet_col,
        how="left",
        validate="many_to_one",
    )

    totals = poems.groupby(poet_col).size().rename("poet_poems")
    combined = combined.merge(totals, on=poet_col, how="left", validate="many_to_one")
    combined["poet_poems"] = combined["poet_poems"].fillna(0).astype("int64")
    combined["poems"] = combined["poems"].astype("int64")

    p_rank = {slug: i for i, slug in enumerate(slugs)}
    m_rank = {name: i for i, name in enumerate(metre_names)}
    combined["_p_rank"] = combined[poet_col].map(p_rank)
    combined["_m_rank"] = combined[metre_col].map(m_rank)
    combined = combined.sort_values(["_p_rank", "_m_rank"]).drop(columns=["_p_rank", "_m_rank"])

    return combined[
        [
            poet_col,
            "poet",
            "death_year",
            "metre_code",
            "metre_id",
            metre_col,
            "poems",
            "poet_poems",
            "share",
        ]
    ].reset_index(drop=True)


def _clean_contingency(table: pd.DataFrame | np.ndarray | Sequence[Sequence[float]]) -> np.ndarray:
    """Return a 2D non-negative float array with all-zero rows and columns removed."""
    arr = np.asarray(table, dtype="float64")
    if arr.size == 0:
        return np.empty((0, 0), dtype="float64")
    if arr.ndim != 2:
        raise ValueError(f"Contingency table must be 2D, got shape {arr.shape}")
    if not np.isfinite(arr).all() or (arr < 0).any():
        raise ValueError("Contingency table must contain finite, non-negative counts")
    if arr.size:
        keep_rows = arr.sum(axis=1) > 0
        keep_cols = arr.sum(axis=0) > 0
        arr = arr[keep_rows][:, keep_cols]
    return arr


def _chi_square_and_dof(arr: np.ndarray) -> tuple[float, int]:
    """Pearson chi-square (no Yates correction) and degrees of freedom of a clean table."""
    r, k = arr.shape
    dof = (r - 1) * (k - 1)
    n = arr.sum()
    if n <= 0 or dof <= 0:
        return 0.0, max(dof, 0)
    chi2 = float(chi2_contingency(arr, correction=False)[0])
    return chi2, dof


def cramers_v(
    table: pd.DataFrame | np.ndarray | Sequence[Sequence[float]], bias_correct: bool = False
) -> float:
    """Cramér's V in [0, 1] between the row and column variables of a contingency table.

    Uses uncorrected Pearson chi-square (correction=False). All-zero rows/columns are
    ignored; a table with fewer than 2 non-empty rows or columns (or 0 observations)
    returns 0.0 because no association can be measured. bias_correct=True applies
    Bergsma's (2013) bias correction.
    """
    arr = _clean_contingency(table)
    n = float(arr.sum())
    r, k = arr.shape
    if n <= 0 or r < 2 or k < 2:
        return 0.0

    chi2, _ = _chi_square_and_dof(arr)
    phi2 = chi2 / n
    if not bias_correct:
        value = np.sqrt(phi2 / (min(r, k) - 1))
        return float(min(1.0, max(0.0, value)))

    if n <= 1:
        return 0.0
    phi2_corr = max(0.0, phi2 - ((k - 1) * (r - 1)) / (n - 1))
    r_corr = r - (r - 1) ** 2 / (n - 1)
    k_corr = k - (k - 1) ** 2 / (n - 1)
    denom = min(r_corr - 1, k_corr - 1)
    if denom <= 0:
        return 0.0
    return float(min(1.0, max(0.0, np.sqrt(phi2_corr / denom))))


def metre_association_table(
    poems: pd.DataFrame, metre_col: str = "metre", poet_col: str = "poet_slug"
) -> pd.DataFrame:
    """Key-value table (columns: measure, value) of poet-metre association and missingness.

    The primary `cramers_v` keeps every ghazal and treats "unknown" as a metre category
    (so no ghazal is dropped). `cramers_v_known_metres` repeats it on named metres only.
    Shares are fractions in [0, 1]; *_percent rows give the same numbers on a 0-100 scale.
    """
    labels = _clean_labels(poems[metre_col])
    known_mask = labels.to_numpy() != UNKNOWN_METRE

    table_all = pd.crosstab(poems[poet_col], labels)
    table_known = pd.crosstab(poems.loc[known_mask, poet_col], labels.loc[known_mask])

    chi2_all, dof_all = _chi_square_and_dof(_clean_contingency(table_all))
    total = len(poems)
    unknown_count = int((~known_mask).sum())
    known_count = int(known_mask.sum())

    metre_cats = table_all.shape[1]
    named_cats = int(sum(cat != UNKNOWN_METRE for cat in table_all.columns))
    poets_count = table_all.shape[0]
    poets_with_unknown = (
        int(table_all[UNKNOWN_METRE].gt(0).sum()) if UNKNOWN_METRE in table_all.columns else 0
    )

    def _lookup_accuracy(ct: pd.DataFrame) -> float:
        n = int(ct.to_numpy().sum())
        return float(ct.max(axis=0).sum() / n) if n else 0.0

    def _baseline(ct: pd.DataFrame) -> float:
        n = int(ct.to_numpy().sum())
        return float(ct.sum(axis=1).max() / n) if n else 0.0

    unknown_share = unknown_count / total if total else 0.0
    rows: list[tuple[str, int | float]] = [
        ("cramers_v", cramers_v(table_all)),
        ("cramers_v_bias_corrected", cramers_v(table_all, bias_correct=True)),
        ("cramers_v_known_metres", cramers_v(table_known)),
        ("cramers_v_known_metres_bias_corrected", cramers_v(table_known, bias_correct=True)),
        ("chi_square", chi2_all),
        ("chi_square_dof", int(dof_all)),
        ("poets", int(poets_count)),
        ("metre_categories", int(metre_cats)),
        ("named_metre_categories", int(named_cats)),
        ("ghazals", int(total)),
        ("known_metre_ghazals", known_count),
        ("unknown_metre_ghazals", unknown_count),
        ("unknown_metre_share", float(unknown_share)),
        ("unknown_metre_percent", float(100.0 * unknown_share)),
        ("poets_with_unknown_metre", poets_with_unknown),
        ("metre_to_poet_accuracy", _lookup_accuracy(table_all)),
        ("metre_to_poet_accuracy_known", _lookup_accuracy(table_known)),
        ("majority_poet_baseline", _baseline(table_all)),
        ("majority_poet_baseline_known", _baseline(table_known)),
    ]

    return pd.DataFrame(
        {
            "measure": pd.Series([r[0] for r in rows], dtype=object),
            "value": pd.Series([r[1] for r in rows], dtype=object),
        },
        columns=["measure", "value"],
    )


def poet_metre_summary(
    poems: pd.DataFrame,
    poet_order: pd.DataFrame,
    top_metres: Sequence[str],
    metre_col: str = "metre",
    poet_col: str = "poet_slug",
) -> pd.DataFrame:
    """One summary row per poet (in poet_order order), all from poems of that poet.

    top_metre is the poet's most frequent named metre (ties broken alphabetically), never
    "unknown"; its shares are given against both the poet's known-metre poems and all of
    the poet's poems. top_metres_share_all is the share of all of the poet's poems that
    fall in top_metres (so the heatmap row's cells sum to top_metres_share_all).
    """
    labels = _clean_labels(poems[metre_col])
    labelled = pd.DataFrame({poet_col: poems[poet_col], "metre": labels})
    by_poet = {slug: group["metre"] for slug, group in labelled.groupby(poet_col, sort=False)}

    columns = [
        poet_col,
        "poet",
        "death_year",
        "poems",
        "known_metre_poems",
        "unknown_metre_poems",
        "unknown_metre_share",
        "distinct_named_metres",
        "top_metre",
        "top_metre_poems",
        "top_metre_share_known",
        "top_metre_share_all",
        "top_metres_covered_poems",
        "top_metres_share_all",
    ]
    if "date_confirmed" in poet_order.columns:
        columns.insert(3, "date_confirmed")

    rows = []
    for item in poet_order.to_dict(orient="records"):
        slug = item[poet_col]
        poet_labels = by_poet.get(slug, pd.Series(dtype=object))
        n_all = int(len(poet_labels))
        named = poet_labels[poet_labels != UNKNOWN_METRE]
        n_known = int(len(named))
        n_unknown = n_all - n_known

        counts = (
            _count_table(named, exclude_unknown=True)
            if n_known
            else pd.DataFrame(columns=["metre", "poems"])
        )
        if n_known:
            top_metre = str(counts.iloc[0]["metre"])
            top_count = int(counts.iloc[0]["poems"])
        else:
            top_metre = UNKNOWN_METRE
            top_count = 0

        top_covered = int(poet_labels.isin(list(top_metres)).sum())
        row = {
            poet_col: slug,
            "poet": item["poet"],
            "death_year": item["death_year"],
            "poems": n_all,
            "known_metre_poems": n_known,
            "unknown_metre_poems": n_unknown,
            "unknown_metre_share": float(n_unknown / n_all) if n_all else 0.0,
            "distinct_named_metres": int(len(counts)),
            "top_metre": top_metre,
            "top_metre_poems": top_count,
            "top_metre_share_known": float(top_count / n_known) if n_known else 0.0,
            "top_metre_share_all": float(top_count / n_all) if n_all else 0.0,
            "top_metres_covered_poems": top_covered,
            "top_metres_share_all": float(top_covered / n_all) if n_all else 0.0,
        }
        if "date_confirmed" in columns:
            row["date_confirmed"] = item["date_confirmed"]
        rows.append(row)

    return pd.DataFrame(rows, columns=columns)


def _wrapped_note(paragraphs: Sequence[str], width_chars: int) -> str:
    """Wrap plain-English note paragraphs to a character width."""
    lines: list[str] = []
    for paragraph in paragraphs:
        lines.extend(textwrap.wrap(paragraph, width=width_chars) or [""])
    return "\n".join(lines)


def _make_fitted_note(fig: Figure, paragraphs: Sequence[str], max_width_px: float, fontsize: float):
    """Create a bottom-left figure text block guaranteed to be <= max_width_px wide.

    Also returns its height in pixels (measured on the live canvas).
    """
    fw = fig.canvas.get_width_height()[0]
    wrap_chars = 120
    note = fig.text(
        18.0 / fw,
        14.0 / fig.canvas.get_width_height()[1],
        "",
        fontsize=fontsize,
        va="bottom",
        ha="left",
        linespacing=1.45,
    )
    for _ in range(6):
        note.set_text(_wrapped_note(paragraphs, wrap_chars))
        fig.canvas.draw()
        bb = note.get_window_extent(fig.canvas.get_renderer())
        if bb.width <= max_width_px:
            return note, bb.height
        wrap_chars = max(40, int(wrap_chars * max_width_px / bb.width * 0.96))
    return note, note.get_window_extent(fig.canvas.get_renderer()).height


def _distance_below_axis(ax, renderer) -> float:
    """Pixel distance from an axes bottom spine down to the bottom of its xlabel (or x-ticks)."""
    ax_bb = ax.get_window_extent(renderer)
    bottoms = [ax_bb.y0]
    xlabel = ax.xaxis.label
    if xlabel.get_text():
        bottoms.append(xlabel.get_window_extent(renderer).y0)
    for t in ax.get_xticklabels():
        if t.get_visible() and t.get_text():
            bottoms.append(t.get_window_extent(renderer).y0)
    return ax_bb.y0 - min(bottoms)


def plot_top_metres(
    top: pd.DataFrame,
    total_poems: int,
    poet_count: int,
    unknown_poems: int,
) -> Figure:
    """Horizontal bar chart of the top named metres with counts and shares labelled.

    "top" has columns metre_code, metre, poems, percent (as from top_named_metres).
    Bar labels show count and percent of all candidate ghazals (percent column).
    """
    with plt.rc_context({"font.family": FONT_FAMILY, "font.size": 10.5}):
        fig = plt.figure(figsize=(13.5, 9.2))
        ax = fig.add_axes([0.35, 0.25, 0.6, 0.68])
        ordered = top.iloc[::-1]
        y = np.arange(len(ordered))
        ax.barh(y, ordered["poems"], color=BAR_COLOR, height=0.72)
        ax.set_yticks(y)
        ax.set_yticklabels(
            [f"{code}  {name}" for code, name in zip(ordered["metre_code"], ordered["metre"])],
            fontsize=10,
        )

        max_count = max(int(ordered["poems"].max()) if len(ordered) else 1, 1)
        for bar, count, pct in zip(ax.patches, ordered["poems"], ordered["percent"]):
            ax.text(
                bar.get_width() + max_count * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"{int(count):,} ({pct:.2f}%)",
                va="center",
                ha="left",
                fontsize=9.5,
            )

        ax.set_title(
            f"Top {len(top)} named metres in the candidate ghazal corpus",
            fontsize=14,
            fontweight="bold",
            pad=12,
        )
        ax.set_xlabel("Number of candidate ghazals (count of poems)")
        ax.set_ylabel("Metre (M-code shared with metre_by_poet.png)")
        ax.grid(axis="x", color="#DCE3EA", alpha=0.8)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)

        top_sum = int(top["poems"].sum())
        top_pct = 100.0 * top_sum / total_poems if total_poems else 0.0
        known_poems = total_poems - unknown_poems
        top_known_pct = 100.0 * top_sum / known_poems if known_poems else 0.0
        unknown_pct = 100.0 * unknown_poems / total_poems if total_poems else 0.0

        paragraphs = [
            (
                f"Counts candidate ghazals only (one Ghazal section, verse, Persian-only, de-duplicated, "
                f"at least 4 couplets): N = {total_poems:,} poems by {poet_count:,} poets. "
                f"Bar labels show count and % of all {total_poems:,} candidate ghazals."
            ),
            (
                f"The {len(top)} named metres shown cover {top_sum:,} ghazals ({top_pct:.2f}% of all candidate ghazals; "
                f"{top_known_pct:.2f}% of the {known_poems:,} ghazals with a known metre)."
            ),
            (
                f"Names joined from metres.json by metre_id (full Rhythm string shown; M-codes also in tables/metres.csv). "
                f"'unknown' metre ({unknown_poems:,} ghazals = {unknown_pct:.2f}% of all) is missing data rather than a named metre, "
                f"so it is not one of the ranked bars (its count is in tables/metre_counts.csv and metre_association.csv)."
            ),
        ]
        fw, fh = fig.canvas.get_width_height()
        note, note_h = _make_fitted_note(fig, paragraphs, fw - 40.0, fontsize=9.2)

        # Fit axes box to measured label widths and the caption height.
        for _ in range(5):
            fig.canvas.draw()
            r = fig.canvas.get_renderer()
            ytick_w = max(
                (t.get_window_extent(r).width for t in ax.get_yticklabels() if t.get_text()),
                default=0.0,
            )
            ylabel_thick = ax.yaxis.label.get_window_extent(r).width
            left_px = ytick_w + ylabel_thick + 38.0
            right_px = fw - 22.0
            top_px = fh - 58.0

            ax.set_position([left_px / fw, 0.25, (right_px - left_px) / fw, 0.5])
            fig.canvas.draw()
            r = fig.canvas.get_renderer()
            below_px = _distance_below_axis(ax, r)
            bottom_px = 14.0 + note_h + 24.0 + below_px
            ax.set_position(
                [left_px / fw, bottom_px / fh, (right_px - left_px) / fw, (top_px - bottom_px) / fh]
            )
            ax.set_xlim(0.0, max_count * 1.2)
            fig.canvas.draw()
            r = fig.canvas.get_renderer()

            # Fit xlim so the longest value label ends inside ax's right edge.
            ax_bb = ax.get_window_extent(r)
            label_right = max((t.get_window_extent(r).x1 for t in ax.texts), default=ax_bb.x0)
            if label_right > ax_bb.x1 - 4.0 or label_right < ax_bb.x1 - 120.0:
                # Current longest label ends at (label_right - ax_bb.x0) data-relative px.
                used_frac = (label_right - ax_bb.x0) / ax_bb.width
                # Right now xlim is max_count * 1.2; adjust so used_frac == 0.93 of new xlim.
                target_used = 0.94
                scale = used_frac / target_used
                ax.set_xlim(0.0, (max_count * 1.2) * scale)
                continue
            break

        fig.canvas.draw()
        return fig


def plot_metre_by_poet(
    shares: pd.DataFrame,
    poet_labels: Sequence[str],
    top: pd.DataFrame,
    total_poems: int,
    unknown_poems: int,
    poets_with_unknown: int | None = None,
    unconfirmed_poets: int | None = None,
) -> Figure:
    """Heatmap of poets x top named metres as shares of each poet's candidate ghazals.

    shares is indexed in the desired top-to-bottom poet order and has columns matching
    top['metre'] (full metre names). Each cell is plotted as a percentage (0-100).
    """
    pct = shares.loc[:, list(top["metre"])].to_numpy(dtype="float64") * 100.0

    with plt.rc_context({"font.family": FONT_FAMILY, "font.size": 10}):
        n_poets, n_metres = pct.shape
        fig = plt.figure(figsize=(13.5, 19.0))
        ax = fig.add_axes([0.14, 0.25, 0.68, 0.65])
        cax = fig.add_axes([0.84, 0.25, 0.018, 0.65])
        key_ax = fig.add_axes([0.14, 0.12, 0.8, 0.08])

        vmax = float(np.ceil(max(pct.max(initial=0.0), 1.0) / 5.0) * 5.0)
        im = ax.imshow(pct, aspect="auto", cmap=HEATMAP_CMAP, vmin=0.0, vmax=vmax)

        ax.set_xticks(np.arange(n_metres))
        ax.set_xticklabels(list(top["metre_code"]), fontsize=11)
        ax.set_yticks(np.arange(n_poets))
        ax.set_yticklabels(list(poet_labels), fontsize=9.0)

        ax.set_xticks(np.arange(-0.5, n_metres, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, n_poets, 1), minor=True)
        ax.grid(which="minor", color="white", linestyle="-", linewidth=0.35)
        ax.tick_params(which="minor", bottom=False, left=False)
        for spine in ax.spines.values():
            spine.set_visible(False)

        ax.set_title(
            f"Metre shares of the {n_poets} candidate poets (top {n_metres} named metres)",
            fontsize=14,
            fontweight="bold",
            pad=12,
        )
        ax.set_xlabel("Metre code (key below; full Rhythm strings in tables/metres.csv)")
        ax.set_ylabel("Poet (ordered top to bottom by death year, Hijri; ties by poet_slug)")

        cbar = fig.colorbar(im, cax=cax)
        cbar.set_label("Share of the poet's candidate ghazals (%)", fontsize=10.5)
        cax.tick_params(labelsize=9.5)

        key_ax.axis("off")
        n_key_cols = 3 if n_metres >= 6 else max(1, n_metres)
        n_key_rows = int(np.ceil(len(top) / n_key_cols)) if len(top) else 1
        col_width = 1.0 / n_key_cols
        row_step = 1.0 / (n_key_rows + 1.1)
        for idx, row in enumerate(top.itertuples(index=False)):
            col = idx // n_key_rows
            r_pos = idx % n_key_rows
            key_ax.text(
                col * col_width + 0.005,
                1.0 - (r_pos + 0.9) * row_step,
                f"{row.metre_code}  {row.short_name}",
                fontsize=10.5,
                va="center",
                ha="left",
            )
        key_ax.text(
            0.005,
            0.04,
            "Key: metre name in parentheses from metres.json (full strings in tables/metres.csv).",
            fontsize=9.0,
            va="bottom",
            ha="left",
            color="#444444",
        )

        top12_sum = int(top["poems"].sum())
        top12_pct = 100.0 * top12_sum / total_poems if total_poems else 0.0
        unknown_pct = 100.0 * unknown_poems / total_poems if total_poems else 0.0
        unconfirmed_text = (
            f"{unconfirmed_poets} of {n_poets} poets have unconfirmed death dates (ValidDeathDate = False). "
            if unconfirmed_poets is not None
            else ""
        )
        unknown_poets_text = (
            f", spread across {poets_with_unknown} of {n_poets} poets"
            if poets_with_unknown is not None
            else ""
        )
        paragraphs = [
            (
                "What is counted: each cell is (ghazals of that poet in that metre) / (all candidate ghazals of that poet), "
                f"as a %. The denominator includes that poet's 'unknown'-metre ghazals and metres outside these {n_metres} "
                "columns, so a row's cells sum to at most 100%."
            ),
            (
                f"Corpus: {total_poems:,} candidate ghazals by {n_poets} poets. The {n_metres} columns cover "
                f"{top12_sum:,} ghazals ({top12_pct:.2f}% of all). 'unknown' metre (metre_id missing or unmapped): "
                f"{unknown_poems:,} ghazals ({unknown_pct:.2f}% of all; not one of the {n_metres} columns{unknown_poets_text})."
            ),
            (
                f"Dates: death years are lunar Hijri from poets.csv (not corrected by hand). {unconfirmed_text}"
                f"Poet names are from candidates.parquet. Colour scale runs 0% to {vmax:.0f}% (maximum cell share rounded "
                "up to a multiple of 5). Exact counts and unrounded shares: tables/metre_by_poet.csv."
            ),
        ]
        fw, fh = fig.canvas.get_width_height()
        note, note_h = _make_fitted_note(fig, paragraphs, fw - 40.0, fontsize=9.2)

        # Measure key panel pixel height from its own text heights.
        fig.canvas.draw()
        r = fig.canvas.get_renderer()
        sample_key_t = next((t for t in key_ax.texts if t.get_text()), None)
        key_line_h = sample_key_t.get_window_extent(r).height if sample_key_t else 16.0
        key_h_px = (n_key_rows + 1.8) * (key_line_h + 9.0)

        # Vertical stack from bottom: note (14 px up), key panel (+24 px gap), xlabel/ticks, heatmap.
        key_bottom_px = 14.0 + note_h + 22.0
        key_top_px = key_bottom_px + key_h_px
        top_px = fh - 58.0

        # Horizontal: reserve room for colorbar and its right-hand labels on the right.
        cbar_block_px = 130.0
        cbar_gap_px = 14.0
        cbar_w_px = 24.0
        for _ in range(4):
            ax.set_position([0.15, 0.25, 0.65, 0.5])
            fig.canvas.draw()
            r = fig.canvas.get_renderer()
            ytick_w = max(
                (t.get_window_extent(r).width for t in ax.get_yticklabels() if t.get_text()),
                default=0.0,
            )
            ylabel_thick = ax.yaxis.label.get_window_extent(r).width
            left_px = ytick_w + ylabel_thick + 38.0

            heatmap_right_px = fw - 24.0 - cbar_block_px - cbar_gap_px - cbar_w_px
            ax_bottom_px = key_top_px + 24.0 + _distance_below_axis(ax, r)
            height_px = top_px - ax_bottom_px

            ax.set_position(
                [left_px / fw, ax_bottom_px / fh, (heatmap_right_px - left_px) / fw, height_px / fh]
            )
            cax.set_position(
                [
                    (heatmap_right_px + cbar_gap_px) / fw,
                    ax_bottom_px / fh,
                    cbar_w_px / fw,
                    height_px / fh,
                ]
            )
            key_ax.set_position(
                [left_px / fw, key_bottom_px / fh, (heatmap_right_px - left_px) / fw, key_h_px / fh]
            )
            fig.canvas.draw()
            r = fig.canvas.get_renderer()

            cbar_right = max(
                [cax.get_window_extent(r).x1]
                + [t.get_window_extent(r).x1 for t in cax.get_yticklabels() if t.get_text()]
                + [cbar.ax.yaxis.label.get_window_extent(r).x1]
            )
            if cbar_right > fw - 12.0:
                cbar_block_px += cbar_right - (fw - 12.0)
                continue
            break

        fig.canvas.draw()
        return fig
