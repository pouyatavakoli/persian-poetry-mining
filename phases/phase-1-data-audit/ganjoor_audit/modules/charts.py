from __future__ import annotations
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

# Muted, colorblind-conscious academic palette with enough variation across figures.
PALETTE = ["#355C7D", "#6C8EAD", "#99B898", "#E6B566", "#D9826B",
           "#8E7DBE", "#4D908E", "#F2CC8F", "#B56576", "#577590"]
BG = "#FBFCFE"
INK = "#263445"
GRID = "#DCE3EA"

def setup_style():
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
        "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "font.family": "DejaVu Sans", "font.size": 10, "axes.titlesize": 14,
        "axes.titleweight": "bold", "axes.edgecolor": GRID, "axes.linewidth": .8,
        "grid.color": GRID, "grid.alpha": .75, "figure.dpi": 130,
        "savefig.dpi": 240
    })

def save_figure(fig, stem: Path, logger):
    stem.parent.mkdir(parents=True, exist_ok=True)
    for ext, kwargs in [
        ("png", {"dpi": 240, "bbox_inches": "tight"}),
        ("svg", {"bbox_inches": "tight"}),
        ("pdf", {"bbox_inches": "tight"})
    ]:
        target = stem.with_suffix("." + ext)
        fig.savefig(target, **kwargs)
    plt.close(fig)
    logger.info("Chart exported: [bold]%s[/bold] (PNG · SVG · PDF)", stem.name)

def frame_axes(ax, title, xlabel=None, ylabel=None):
    ax.set_title(title, loc="left", pad=13, color=INK)
    if xlabel: ax.set_xlabel(xlabel)
    if ylabel: ax.set_ylabel(ylabel)
    ax.grid(axis="x", linestyle="--", linewidth=.65)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

def query(conn, sql, params=()):
    return conn.execute(sql, params).fetchall()

def chart_scope(conn, poem_n, verse_n, word_cap):
    """State what each chart counts and what it leaves out."""
    count=lambda sql: conn.execute(sql).fetchone()[0]
    return {
        "00_audit_pipeline":{"population":"None (diagram)","records":None,"filter":"None"},
        "01_poems_by_poet":{"population":"Poem records","records":poem_n,"filter":"20 poets with the most records"},
        "02_poem_word_count":{"population":"Poem records, verse and prose",
            "records":count(f"SELECT COUNT(*) FROM poems WHERE word_count_whitespace<={word_cap}"),
            "filter":f"Up to {word_cap:,} words; the median line uses all records"},
        "03_verse_count":{"population":"Poem records, verse and prose",
            "records":count("SELECT COUNT(*) FROM poems WHERE verse_count<=500"),"filter":"Up to 500 verse records"},
        "04_metre_distribution":{"population":"Poem records","records":poem_n,"filter":"16 most frequent poem-level labels"},
        "05_metadata_completeness":{"population":"Poem records","records":poem_n,"filter":"None"},
        "06_verse_positions":{"population":"Verse records","records":verse_n,"filter":"None"},
        "07_quality_checks":{"population":"Poem or verse records, depending on the check","records":None,
            "filter":"12 highest rates among checks with at least one affected record"},
        "08_annotation_coverage":{"population":"Poem records","records":poem_n,"filter":"None"},
        "09_section_types":{"population":"Section records","records":count("SELECT COUNT(*) FROM sections"),"filter":"None"},
        "10_verse_and_prose":{"population":"Poem records (left), words (right)","records":poem_n,"filter":"None"},
    }

def create_charts(conn, assets: Path, logger):
    setup_style()
    assets.mkdir(parents=True, exist_ok=True)
    exported = []
    poem_n = conn.execute("SELECT COUNT(*) FROM poems").fetchone()[0]
    verse_n = conn.execute("SELECT COUNT(*) FROM verses").fetchone()[0]
    if poem_n == 0:
        logger.warning("No poem records; chart generation skipped.")
        return exported

    # 00. Pipeline diagram
    fig, ax = plt.subplots(figsize=(13, 3.3))
    ax.set_xlim(0, 13); ax.set_ylim(0, 3); ax.axis("off")
    nodes = [("Discover", "Read-only source"), ("Parse", "One file at a time"),
             ("Store", "Disk-backed SQLite"), ("Audit", "SQL aggregates"),
             ("Export", "CSV · JSONL · charts")]
    xs = [0.25, 2.85, 5.45, 8.05, 10.65]
    for i, ((title, sub), x) in enumerate(zip(nodes, xs)):
        ax.text(x + .95, 1.55, f"{title}\n{sub}", ha="center", va="center", fontsize=10.5,
                bbox=dict(boxstyle="round,pad=.8", facecolor=PALETTE[i], edgecolor="none",
                          alpha=.95), color="white", fontweight="bold")
        if i < len(xs)-1:
            ax.annotate("", xy=(xs[i+1]-.12, 1.55), xytext=(x+1.95, 1.55),
                        arrowprops=dict(arrowstyle="-|>", lw=1.8, color=INK))
    ax.text(6.5, .45, "Bounded working memory  •  incremental checkpoints  •  reproducible outputs",
            ha="center", fontsize=9, color="#64748B")
    stem = assets / "00_audit_pipeline"; save_figure(fig, stem, logger); exported.append(stem.name)

    # 01. Poet distribution
    rows = query(conn, """SELECT poet, COUNT(*) n FROM poems GROUP BY poet ORDER BY n DESC LIMIT 20""")
    if rows:
        rows = list(reversed(rows))
        fig, ax = plt.subplots(figsize=(10, max(5, .34*len(rows))))
        ax.barh([r[0] or "(unknown)" for r in rows], [r[1] for r in rows],
                color=[PALETTE[i % len(PALETTE)] for i in range(len(rows))])
        frame_axes(ax, "Poem records by poet", "Poem records")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        fig.tight_layout()
        stem=assets/"01_poems_by_poet"; save_figure(fig,stem,logger); exported.append(stem.name)

    # 02. Word count histogram using SQL bins; no full column loaded into RAM.
    max_words = conn.execute("SELECT COALESCE(MAX(word_count_whitespace),0) FROM poems").fetchone()[0]
    cap = max(1, min(int(max_words), 2000))
    bin_width = max(1, (cap + 39)//40)
    rows = query(conn, """SELECT MIN(word_count_whitespace / ?) AS bin, COUNT(*)
        FROM poems WHERE word_count_whitespace <= ? GROUP BY word_count_whitespace / ? ORDER BY bin""",
        (bin_width, cap, bin_width))
    fig, ax = plt.subplots(figsize=(10, 5.2))
    if rows:
        xs=[r[0]*bin_width for r in rows]; ys=[r[1] for r in rows]
        ax.bar(xs, ys, width=bin_width*.88, align="edge", color=PALETTE[1], edgecolor="white")
    frame_axes(ax, "Poem length distribution", "Whitespace-delimited words (upper tail clipped at 2,000)", "Poems")
    median=conn.execute("SELECT word_count_whitespace FROM poems ORDER BY word_count_whitespace LIMIT 1 OFFSET ?",(poem_n//2,)).fetchone()[0]
    ax.axvline(median,color=PALETTE[4],linestyle="--",lw=2,label=f"Median ≈ {median:,}")
    ax.legend(frameon=False)
    fig.tight_layout()
    stem=assets/"02_poem_word_count"; save_figure(fig,stem,logger); exported.append(stem.name)

    # 03. Verse-count distribution (bounded bins)
    rows=query(conn, """SELECT MIN(verse_count / 5), COUNT(*) FROM poems
        WHERE verse_count <= 500 GROUP BY verse_count / 5 ORDER BY 1""")
    fig,ax=plt.subplots(figsize=(10,5.2))
    if rows: ax.bar([r[0]*5 for r in rows],[r[1] for r in rows],width=4.3,align="edge",color=PALETTE[2])
    frame_axes(ax,"Verse count per poem","Verses per poem (upper tail clipped at 500)","Poems")
    fig.tight_layout()
    stem=assets/"03_verse_count";save_figure(fig,stem,logger);exported.append(stem.name)

    # 04. Metre distribution
    rows=query(conn, """SELECT CASE WHEN metre IS NULL OR TRIM(metre)='' THEN
        CASE metre_level WHEN 'section' THEN 'Recorded on a section only' ELSE 'None at any level' END ELSE metre END, COUNT(*)
        FROM poems GROUP BY 1 ORDER BY 2 DESC LIMIT 16""")
    if rows:
        rows=list(reversed(rows))
        fig,ax=plt.subplots(figsize=(10,max(4.8,.32*len(rows))))
        ax.barh([r[0] for r in rows],[r[1] for r in rows],
                color=[PALETTE[i%len(PALETTE)] for i in range(len(rows))])
        frame_axes(ax,"Most frequent metre labels","Poems")
        fig.tight_layout()
        stem=assets/"04_metre_distribution";save_figure(fig,stem,logger);exported.append(stem.name)

    # 05. Metadata completeness
    fields=[("Metre (poem level)","metre_level='poem'"),("Metre (any level)","metre_level<>'none'"),
            ("Rhyme letters (poem level)","rhyme_level='poem'"),("Rhyme letters (any level)","rhyme_level<>'none'"),
            ("Source name","TRIM(COALESCE(source_name,''))<>''"),("Summary","TRIM(COALESCE(summary,''))<>''")]
    labels=[]; rates=[]
    for label,condition in fields:
        present=conn.execute(f"SELECT COUNT(*) FROM poems WHERE {condition}").fetchone()[0]
        labels.append(label);rates.append(100*present/poem_n)
    fig,ax=plt.subplots(figsize=(9,4.8))
    bars=ax.barh(labels,rates,color=PALETTE[:len(labels)])
    ax.set_xlim(0,110);frame_axes(ax,"Selected metadata completeness","Records with non-empty value (%)")
    for bar,val in zip(bars,rates):ax.text(val+1,bar.get_y()+bar.get_height()/2,f"{val:.1f}%",va="center",fontsize=9)
    fig.tight_layout()
    stem=assets/"05_metadata_completeness";save_figure(fig,stem,logger);exported.append(stem.name)

    # 06. Verse positions
    if verse_n:
        rows=query(conn,"""SELECT COALESCE(NULLIF(TRIM(position),''),'Missing'),COUNT(*)
            FROM verses GROUP BY 1 ORDER BY 2 DESC LIMIT 14""")
        rows=list(reversed(rows))
        fig,ax=plt.subplots(figsize=(9,max(4.5,.32*len(rows))))
        ax.barh([r[0] for r in rows],[r[1] for r in rows],
                color=[PALETTE[i%len(PALETTE)] for i in range(len(rows))])
        frame_axes(ax,"Verse layout-position values","Verse records")
        fig.tight_layout()
        stem=assets/"06_verse_positions";save_figure(fig,stem,logger);exported.append(stem.name)

    # 07. Quality indicators
    quality_path=assets.parent/"quality_checks.json"
    if quality_path.exists():
        quality=json.loads(quality_path.read_text(encoding="utf-8"))
        quality=[q for q in quality if q["affected_records"]]
        quality=sorted(quality,key=lambda x:x["affected_pct"])[-12:]
        if quality:
            fig,ax=plt.subplots(figsize=(10,max(4.8,.36*len(quality))))
            ax.barh([q["check"] for q in quality],[q["affected_pct"] for q in quality],
                    color=[PALETTE[i%len(PALETTE)] for i in range(len(quality))])
            frame_axes(ax,"Data-quality review indicators","Affected records (%)")
            for i,q in enumerate(quality):ax.text(q["affected_pct"]+.4,i,f'{q["affected_pct"]:.2f}%',va="center",fontsize=8)
            fig.tight_layout()
            stem=assets/"07_quality_checks";save_figure(fig,stem,logger);exported.append(stem.name)

    # 08. Annotation coverage
    vals=[
        conn.execute("SELECT COUNT(*) FROM poems WHERE literary_tag_count>0").fetchone()[0],
        conn.execute("SELECT COUNT(*) FROM poems WHERE literary_tag_count=0").fetchone()[0],
        conn.execute("SELECT COUNT(*) FROM poems WHERE other_tag_count>0").fetchone()[0],
        conn.execute("SELECT COUNT(*) FROM poems WHERE other_tag_count=0").fetchone()[0]]
    labels=["Literary tags · yes","Literary tags · no","Other tags · yes","Other tags · no"]
    fig,ax=plt.subplots(figsize=(9,4.8))
    ax.bar(labels,vals,color=PALETTE[:4])
    frame_axes(ax,"Annotation coverage","Annotation group","Poems")
    ax.tick_params(axis="x",rotation=12)
    fig.tight_layout()
    stem=assets/"08_annotation_coverage";save_figure(fig,stem,logger);exported.append(stem.name)

    # 09. Section-type profile
    rows=query(conn,"""SELECT COALESCE(NULLIF(TRIM(section_type),''),'Not specified'),COUNT(*)
        FROM sections GROUP BY 1 ORDER BY 2 DESC LIMIT 14""")
    if rows:
        rows=list(reversed(rows))
        fig,ax=plt.subplots(figsize=(9,max(4.5,.32*len(rows))))
        ax.barh([r[0] for r in rows],[r[1] for r in rows],
                color=[PALETTE[i%len(PALETTE)] for i in range(len(rows))])
        frame_axes(ax,"Section types","Section records")
        fig.tight_layout()
        stem=assets/"09_section_types";save_figure(fig,stem,logger);exported.append(stem.name)

    # 10. Verse and prose, by records and by words
    kinds=query(conn,"SELECT text_kind,COUNT(*) FROM poems GROUP BY 1 ORDER BY 2 DESC")
    words=conn.execute("SELECT SUM(verse_words),SUM(prose_words),SUM(comment_words) FROM poems").fetchone()
    fig,axes=plt.subplots(1,2,figsize=(11,4.6))
    for ax,labels,values,title in [(axes[0],[k[0].title() for k in kinds],[k[1] for k in kinds],"Poem records by kind"),
                                   (axes[1],["Verse","Prose","Comment"],words,"Words by kind")]:
        bars=ax.bar(labels,values,color=PALETTE[:len(labels)])
        frame_axes(ax,title)
        ax.grid(False)
        ax.yaxis.set_major_formatter(lambda x,_:f"{x:,.0f}")
        ax.bar_label(bars,labels=[f"{100*v/max(1,sum(values)):.1f}%" for v in values],padding=3,fontsize=9)
    fig.tight_layout()
    stem=assets/"10_verse_and_prose";save_figure(fig,stem,logger);exported.append(stem.name)

    scope=chart_scope(conn,poem_n,verse_n,cap)
    manifest={"formats":["png","svg","pdf"],"charts":[{"name":name,**scope[name]} for name in exported],
              "note":"Charts use SQL aggregates; full text columns are not loaded into memory."}
    (assets/"asset_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    return exported
