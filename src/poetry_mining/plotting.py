"""Helpers shared by every chart."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.figure import Figure


def save_figure(fig: Figure, path: Path | str) -> Path:
    """Save a figure as a 200 dpi PNG, creating its folder if needed, then close it."""
    path = Path(path)
    if path.suffix.lower() != ".png":
        raise ValueError(f"Figures are saved as PNG, but the path is {path.name}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path
