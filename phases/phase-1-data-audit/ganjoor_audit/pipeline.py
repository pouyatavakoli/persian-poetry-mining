from __future__ import annotations
import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from rich.progress import (
    Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn,
    TimeElapsedColumn, MofNCompleteColumn
)
from .modules.settings import RunConfig
from .modules.logging_setup import configure_logging
from .modules.discovery import build_file_index, selected_paths
from .modules.storage import connect_db, insert_rows, export_table_csv, export_table_jsonl
from .modules.extract import load_manifest, load_reference_files, extract_poem, read_json
from .modules.audit import run_quality_checks, check_references, profile_text
from .modules.charts import create_charts
from .modules.provenance import dataset_version, environment
from .modules.report import create_html_report, publish_results, write_json

REPO_URL = "https://github.com/ganjoor/ganjoor-data"

def run_audit(config: RunConfig):
    out=config.output_dir
    for folder in [out,config.tables_dir,config.data_dir_out,config.assets_dir,out/"work"]:
        folder.mkdir(parents=True,exist_ok=True)
    logger,console=configure_logging(out,config.log_level)
    started=time.time()
    logger.info("[bold]Ganjoor Audit[/bold] · memory-conscious mode")
    logger.info("Source: %s",config.data_dir)
    if not (config.data_dir/"manifest.json").is_file():
        raise FileNotFoundError(f"manifest.json not found under {config.data_dir}")
    if config.sample_size<0: raise ValueError("--sample must be zero or a positive integer")
    if config.sample_mode not in {"random","first"}: raise ValueError("sample_mode must be random or first")

    db=connect_db(config.db_path)
    try:
        with Progress(
            SpinnerColumn(style="cyan"), TextColumn("[progress.description]{task.description}"),
            BarColumn(bar_width=32), TaskProgressColumn(), MofNCompleteColumn(),
            TimeElapsedColumn(), console=console, transient=False
        ) as progress:
            stage=progress.add_task("[bold cyan]Stage 1/7 · Read manifest and reference dictionaries",total=1)
            manifest,poet_by_slug=load_manifest(config.data_dir)
            ref_profiles,ref_errors=load_reference_files(config.data_dir,db,logger)
            progress.update(stage,completed=1)
            write_json(out/"reference_file_profiles.json",ref_profiles)
            progress.console.print(f"[green]Manifest loaded[/green] · schema={manifest.get('SchemaVersion')} · published poems={manifest.get('PoemsCount')}")

            stage=progress.add_task("[bold cyan]Stage 2/7 · Discover and index source files",total=None)
            discovered,selected=build_file_index(config.data_dir,db,progress,logger,
                config.sample_size,config.sample_mode,config.seed)
            progress.update(stage,total=1,completed=1)
            is_sample=selected<discovered
            if is_sample:
                logger.warning("Sample run: %s of %s candidate paths. Rates are not corpus-wide.",
                               f"{selected:,}",f"{discovered:,}")

            stage=progress.add_task("[bold cyan]Stage 3/7 · Parse and extract records",total=selected)
            parse_errors=[];invalid_records=[]
            batch={"poems":[],"verses":[],"sections":[],"literary_tags":[],"poem_tags":[]}
            processed=valid=0
            poems_jsonl=(config.data_dir_out/"poems_preprocessed.jsonl").open("w",encoding="utf-8")
            verses_jsonl=(config.data_dir_out/"verses_preprocessed.jsonl").open("w",encoding="utf-8")
            try:
                for (relative,) in db.execute("SELECT path FROM file_index ORDER BY path"):
                    processed+=1
                    path=config.data_dir/relative
                    try:
                        result=extract_poem(path,config.data_dir,poet_by_slug)
                        if result is None:
                            invalid_records.append({"file":relative,"reason":"Not a poem record: expected Id and Verses list"})
                        else:
                            poem,verses,sections,literary,tags=result
                            valid+=1
                            batch["poems"].append(poem)
                            batch["verses"].extend(verses)
                            batch["sections"].extend(sections)
                            batch["literary_tags"].extend(literary)
                            batch["poem_tags"].extend(tags)
                            poems_jsonl.write(json.dumps(poem,ensure_ascii=False)+"\n")
                            for verse in verses: verses_jsonl.write(json.dumps(verse,ensure_ascii=False)+"\n")
                    except Exception as exc:
                        parse_errors.append({"file":relative,"error":str(exc)})
                        logger.warning("Parse failure: %s · %s",relative,exc)
                    if processed%config.commit_every==0 or processed==selected:
                        for table,rows in batch.items():
                            insert_rows(db,table,rows)
                            rows.clear()
                        db.commit()
                        progress.update(stage,completed=processed,
                            description=f"[bold cyan]Stage 3/7 · Parsing · valid poems {valid:,} · errors {len(parse_errors):,}")
                        write_json(out/"progress.json",{"processed_files":processed,"selected_files":selected,
                            "valid_poems":valid,"parse_errors":len(parse_errors),
                            "updated_utc":datetime.now(timezone.utc).isoformat()})
            finally:
                poems_jsonl.close();verses_jsonl.close()
            progress.update(stage,completed=selected)
            logger.info("Extraction complete · poems=%s · verses=%s · sections=%s · literary tags=%s · other tags=%s",
                f"{valid:,}",f"{db.execute('SELECT COUNT(*) FROM verses').fetchone()[0]:,}",
                f"{db.execute('SELECT COUNT(*) FROM sections').fetchone()[0]:,}",
                f"{db.execute('SELECT COUNT(*) FROM literary_tags').fetchone()[0]:,}",
                f"{db.execute('SELECT COUNT(*) FROM poem_tags').fetchone()[0]:,}")

            stage=progress.add_task("[bold cyan]Stage 4/7 · Export analytical tables",total=5)
            for i,table in enumerate(["poems","verses","sections","literary_tags","poem_tags"],1):
                export_table_csv(db,table,config.tables_dir/f"{table}.csv")
                progress.update(stage,completed=i,description=f"[bold cyan]Stage 4/7 · Exporting {table}.csv")
            progress.update(stage,completed=5)

            stage=progress.add_task("[bold cyan]Stage 5/7 · Quality and reference-integrity checks",total=2)
            quality=run_quality_checks(db,out)
            profile=profile_text(db,out)
            progress.update(stage,completed=1)
            ref_checks=check_references(db)
            write_json(out/"referential_integrity.json",ref_checks)
            write_json(out/"parse_errors.json",{"poem_parse_errors":parse_errors,
                "invalid_records":invalid_records,"reference_file_errors":ref_errors})
            progress.update(stage,completed=2)

            stage=progress.add_task("[bold cyan]Stage 6/7 · Build charts and diagrams",total=1)
            chart_names=create_charts(db,config.assets_dir,logger)
            progress.update(stage,completed=1)

            stage=progress.add_task("[bold cyan]Stage 7/7 · Summary and HTML report",total=1)
            poem_n=db.execute("SELECT COUNT(*) FROM poems").fetchone()[0]
            verse_n=db.execute("SELECT COUNT(*) FROM verses").fetchone()[0]
            metrics={
                "generated_utc":datetime.now(timezone.utc).isoformat(),"source_repo":REPO_URL,
                "source_version":dataset_version(config.data_dir),"environment":environment(),
                "source_manifest_generated_at":manifest.get("GeneratedAtUtc"),
                "schema_version":manifest.get("SchemaVersion"),"is_sample":is_sample,
                "sample_size":selected if is_sample else None,
                "sample_mode":config.sample_mode if is_sample else None,
                "sample_seed":config.seed if is_sample and config.sample_mode=="random" else None,
                "poem_files_discovered":discovered,"files_selected":selected,"poem_records":poem_n,
                "verse_records":verse_n,"section_records":db.execute("SELECT COUNT(*) FROM sections").fetchone()[0],
                "literary_annotation_records":db.execute("SELECT COUNT(*) FROM literary_tags").fetchone()[0],
                "other_tag_records":db.execute("SELECT COUNT(*) FROM poem_tags").fetchone()[0],
                "poets_observed":db.execute("SELECT COUNT(DISTINCT poet) FROM poems").fetchone()[0],
                "parse_errors":len(parse_errors),"invalid_records":len(invalid_records),
                "reference_file_errors":len(ref_errors),
                "manifest_counts":{k:manifest.get(k) for k in ("PoetsCount","PoemsCount","PeopleCount",
                    "LocationsCount","GeoTagsCount","PersonTagsCount","LiteraryDevicesCount",
                    "LiteraryConceptsCount","LiteraryTagsCount")},
                "text_profile":profile,
                "machine_marked_summaries":db.execute("SELECT COUNT(*) FROM poems WHERE summary LIKE 'هوش مصنوعی%'").fetchone()[0],
                "normalization":"Unicode NFC; Arabic Yeh/Kaf variants mapped to Persian forms; tatweel removed; whitespace collapsed; punctuation and ZWNJ retained; model field additionally removes Arabic diacritics.",
                "storage_strategy":"One source JSON parsed at a time; records committed to SQLite in batches; CSV/JSONL exports streamed in bounded batches.",
                "limitations":["Optional metadata missingness is not automatically a defect.",
                    "Duplicate normalized texts are review candidates, not automatic deletions.",
                    "Sample results are not corpus-wide estimates.",
                    "Index-shard reconciliation is not included.",
                    "Most PoemSummary texts are marked by the source as AI generated and are not ground truth.",
                    "Untagged poems are presumed, not confirmed, to be Persian."]
            }
            write_json(out/"audit_summary.json",metrics)
            create_html_report(out,metrics,quality,chart_names)
            publish_results(out,chart_names)
            progress.update(stage,completed=1)
        elapsed=round(time.time()-started,2)
        write_json(out/"run_manifest.json",{"finished_utc":datetime.now(timezone.utc).isoformat(),
            "elapsed_seconds":elapsed,"config":{"sample_size":config.sample_size,
            "sample_mode":config.sample_mode,"seed":config.seed,"commit_every":config.commit_every},
            "charts":chart_names})
        logger.info("[bold green]Audit completed in %.1f seconds.[/bold green]",elapsed)
        logger.info("Report: [link=file://%s]%s[/link]",out/"index.html",out/"index.html")
        logger.info("Charts: %s",config.assets_dir)
        return metrics
    finally:
        db.close()
