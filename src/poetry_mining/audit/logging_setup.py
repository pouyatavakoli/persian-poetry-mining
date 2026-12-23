from __future__ import annotations
import logging
from pathlib import Path
from rich.console import Console
from rich.logging import RichHandler

def configure_logging(output_dir: Path, level: str = "INFO"):
    output_dir.mkdir(parents=True, exist_ok=True)
    console = Console()
    logger = logging.getLogger("poetry_mining.audit")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.handlers.clear()
    logger.propagate = False

    rich_handler = RichHandler(
        console=console, show_time=True, show_level=True, show_path=False,
        rich_tracebacks=True, markup=True, log_time_format="[%H:%M:%S]"
    )
    rich_handler.setLevel(getattr(logging, level.upper(), logging.INFO))
    rich_handler.setFormatter(logging.Formatter("%(message)s"))
    file_handler = logging.FileHandler(output_dir / "run.log", encoding="utf-8", mode="w")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(message)s", "%Y-%m-%d %H:%M:%S"
    ))
    logger.addHandler(rich_handler)
    logger.addHandler(file_handler)
    return logger, console
