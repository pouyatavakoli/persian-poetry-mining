"""Every location the project reads from or writes to.

Scripts import these instead of building paths by hand, so they work from any folder.
"""

from pathlib import Path

# src/poetry_mining/paths.py -> repository root. Needs the editable install (pip install -e).
ROOT = Path(__file__).resolve().parents[2]

DATA = ROOT / "data"
DATASET = DATA / "raw" / "ganjoor-data"
AUDIT_OUTPUT = DATA / "interim" / "audit"
AUDIT_DB = AUDIT_OUTPUT / "work" / "audit.sqlite3"
PROCESSED = DATA / "processed"

PHASES = {
    1: "phase-1-data-audit",
    2: "phase-2-exploration",
    3: "phase-3-baseline",
    4: "phase-4-style-models",
    5: "phase-5-topics",
    6: "phase-6-networks",
    7: "phase-7-error-analysis",
    8: "phase-8-final-report",
}


def phase_dir(number: int) -> Path:
    """Return the report folder of a phase, such as reports/phase-2-exploration."""
    if number not in PHASES:
        raise ValueError(f"There is no phase {number}. Use a number from 1 to {len(PHASES)}.")
    return ROOT / "reports" / PHASES[number]


def figures_dir(number: int) -> Path:
    """Return the folder for the figures (PNG) of a phase."""
    return phase_dir(number) / "figures"


def tables_dir(number: int) -> Path:
    """Return the folder for the result tables (CSV) of a phase."""
    return phase_dir(number) / "tables"
