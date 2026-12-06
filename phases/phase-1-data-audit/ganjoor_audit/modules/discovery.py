from __future__ import annotations
import os
import random
import sqlite3
from pathlib import Path
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, TimeElapsedColumn

EXCLUDED_NAMES = {"poet.json", "_cat.json"}

def iter_poem_json_paths(root: Path):
    """Deterministic, directory-at-a-time traversal; does not build a corpus-sized path list."""
    for current, dirs, names in os.walk(root / "poets"):
        dirs.sort()
        for name in sorted(names):
            if name.lower().endswith(".json") and name not in EXCLUDED_NAMES:
                yield Path(current) / name

def build_file_index(root: Path, connection: sqlite3.Connection, progress: Progress, logger,
                     sample_size: int = 0, sample_mode: str = "random", seed: int = 42):
    """Index paths on disk. For random samples use reservoir sampling with O(sample_size) RAM."""
    connection.execute("DROP TABLE IF EXISTS file_index")
    connection.execute("""CREATE TABLE file_index (
        id INTEGER PRIMARY KEY, path TEXT NOT NULL, poet_slug TEXT NOT NULL
    )""")
    rng = random.Random(seed)
    reservoir = []
    count = 0
    task = progress.add_task("[cyan]Discovering poem JSON files", total=None)
    for path in iter_poem_json_paths(root):
        count += 1
        rel = path.relative_to(root).as_posix()
        parts = Path(rel).parts
        slug = parts[1] if len(parts) > 2 else ""
        if sample_size <= 0 or sample_mode == "first":
            connection.execute("INSERT INTO file_index(path, poet_slug) VALUES (?, ?)", (rel, slug))
        elif sample_mode == "random":
            item = (rel, slug)
            if len(reservoir) < sample_size:
                reservoir.append(item)
            else:
                j = rng.randrange(count)
                if j < sample_size:
                    reservoir[j] = item
        if count % 1000 == 0:
            progress.update(task, description=f"[cyan]Discovering poem JSON files · {count:,} found")
            if count % 10000 == 0:
                connection.commit()
    if sample_size > 0 and sample_mode == "random":
        connection.executemany("INSERT INTO file_index(path, poet_slug) VALUES (?, ?)", reservoir)
    connection.commit()
    progress.update(task, completed=1, total=1, description=f"[green]Discovery complete · {count:,} candidate files")
    selected = connection.execute("SELECT COUNT(*) FROM file_index").fetchone()[0]
    logger.info("Discovered %s candidate JSON files; selected %s for processing.",
                f"{count:,}", f"{selected:,}")
    return count, selected

def selected_paths(connection: sqlite3.Connection):
    cursor = connection.execute("SELECT path FROM file_index ORDER BY path")
    for (path,) in cursor:
        yield path
