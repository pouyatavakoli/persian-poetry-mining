from __future__ import annotations
import html
import json
import shutil
from pathlib import Path

def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

RESULT_FILES = ["audit_summary.json", "referential_integrity.json", "reference_file_profiles.json",
                "tables/quality_checks.csv", "tables/text_kinds.csv", "tables/languages.csv",
                "tables/metadata_levels.csv"]

def publish_results(output_dir: Path, charts: list[str]):
    """Collect the small files that are safe to commit: no poem text and no local paths."""
    target = output_dir / "results"
    shutil.rmtree(target, ignore_errors=True)
    names = RESULT_FILES + ["assets/asset_manifest.json"] + [f"assets/{name}.png" for name in charts]
    for name in names:
        source = output_dir / name
        if source.is_file():
            # The published copy mirrors reports/phase-1-data-audit, where charts are in figures/.
            destination = target / name.replace("assets/", "figures/", 1)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)

def html_table(headers, rows):
    head = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    text = lambda v: f"{v:,}" if isinstance(v, int) else str(v)
    lines = "".join("<tr>" + "".join(f"<td>{html.escape(text(v))}</td>" for v in row) + "</tr>" for row in rows)
    return f'<div style="overflow-x:auto"><table><thead><tr>{head}</tr></thead><tbody>{lines}</tbody></table></div>'

def create_html_report(output_dir: Path, metrics: dict, quality: list, assets: list[str]):
    cards = [
        ("Poem records", metrics.get("poem_records", 0)),
        ("Verse records", metrics.get("verse_records", 0)),
        ("Poets observed", metrics.get("poets_observed", 0)),
        ("Parse errors", metrics.get("parse_errors", 0)),
    ]
    card_html = "".join(f'<article class="kpi"><span>{html.escape(str(k))}</span><strong>{v:,}</strong></article>' for k,v in cards)
    rows = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in
        [q["check"], f'{q["affected_records"]:,}', f'{q["affected_pct"]:.2f}%', q["severity"], q["interpretation"]]) + "</tr>"
        for q in quality
    )
    links = [
        ("Poems CSV","tables/poems.csv"),("Verses CSV","tables/verses.csv"),
        ("Sections CSV","tables/sections.csv"),("Literary tags CSV","tables/literary_tags.csv"),
        ("Other tags CSV","tables/poem_tags.csv"),("Quality checks CSV","tables/quality_checks.csv"),
        ("Audit summary JSON","audit_summary.json"),("Reference integrity JSON","referential_integrity.json"),
        ("Run log","run.log"),("SQLite working database","work/audit.sqlite3")
    ]
    link_html = "".join(f'<li><a href="{u}">{html.escape(label)}</a></li>' for label,u in links if (output_dir/u).exists())
    chart_html = "".join(f'<figure><img src="assets/{name}.png" alt="{html.escape(name)}"><figcaption>{html.escape(name.replace("_"," ").title())}</figcaption></figure>'
                         for name in assets if (output_dir/"assets"/f"{name}.png").exists())
    profile = metrics.get("text_profile", {})
    kind_html = html_table(["Text kind", "Poems", "Verse words", "Prose words", "Median words", "Longest"],
        [[k["text_kind"], k["poems"], k["verse_words"], k["prose_words"], k["median_words"], k["max_words"]]
         for k in profile.get("text_kinds", [])])
    language_html = html_table(["Language tags", "Poems"],
        [[x["language_tags"], x["poems"]] for x in profile.get("languages", [])])
    level_html = html_table(["Field", "Recorded on", "Poems"],
        [[x["field"], x["level"], x["poems"]] for x in profile.get("metadata_levels", [])])
    version = metrics.get("source_version", {})
    sample_note = ("This is a sample run. Percentages and distributions must not be reported as corpus-wide estimates."
                   if metrics.get("is_sample") else "The full discovered candidate set was selected for processing.")
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ganjoor Audit Report</title><style>
:root{{--ink:#263445;--muted:#64748b;--line:#dce3ea;--paper:#fbfcfe;--blue:#355c7d}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:15px/1.6 Inter,system-ui,sans-serif}}
header{{background:linear-gradient(120deg,#223c55,#426b82);color:white;padding:38px max(5vw,24px)}}
header p{{color:#d8e5ee;margin-bottom:0}}main{{max-width:1200px;margin:28px auto;padding:0 22px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px}}
.kpi,.panel{{background:white;border:1px solid var(--line);border-radius:13px;padding:18px}}
.kpi span{{display:block;color:var(--muted)}}.kpi strong{{font-size:28px}}
.panel{{margin:18px 0}}h2{{margin-top:0}}a{{color:#245d8c}}table{{border-collapse:collapse;width:100%;font-size:13px}}
th,td{{text-align:left;padding:10px;border-bottom:1px solid var(--line);vertical-align:top}}th{{background:#f0f4f8}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:18px}}
figure{{margin:0;background:white;border:1px solid var(--line);border-radius:12px;padding:12px}}
figure img{{width:100%;height:auto}}figcaption{{color:var(--muted);font-size:12px}}
.note{{border-left:4px solid #d69e4c;background:#fff8e9;padding:12px 16px;border-radius:5px}}
</style></head><body><header><h1>Ganjoor Dataset Audit</h1><p>Generated {html.escape(str(metrics.get("generated_utc","")))} · Schema {html.escape(str(metrics.get("schema_version","unknown")))} · Dataset commit {html.escape(str(version.get("commit") or "unknown"))}</p></header>
<main><div class="note">{html.escape(sample_note)}</div><section class="grid" style="margin:18px 0">{card_html}</section>
<section class="panel"><h2>Visual analysis</h2><div class="gallery">{chart_html}</div></section>
<section class="panel"><h2>Verse and prose</h2>{kind_html}</section>
<section class="panel"><h2>Language tags</h2>{language_html}</section>
<section class="panel"><h2>Where metre and rhyme are recorded</h2>{level_html}</section>
<section class="panel"><h2>Quality review</h2><div style="overflow-x:auto"><table><thead><tr><th>Check</th><th>Affected</th><th>Rate</th><th>Severity</th><th>Interpretation</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section class="panel"><h2>Downloads and artifacts</h2><ul>{link_html}</ul><p>Chart assets are available as PNG, SVG and PDF in the <code>assets/</code> folder.</p></section>
<section class="panel"><h2>Interpretation notes</h2><ul>
<li>Missing optional metadata is not automatically a defect; assess by poetic form and task.</li>
<li>Exact normalized-text duplicates are review candidates, not automatic deletions.</li>
<li>Raw, normalized and model-oriented text fields are retained separately.</li>
<li>Most poem summaries are marked by the source as AI generated. Do not use them as labels or features.</li>
<li>Index-shard reconciliation is not performed by this release.</li></ul></section></main></body></html>"""
    (output_dir/"index.html").write_text(page,encoding="utf-8")
