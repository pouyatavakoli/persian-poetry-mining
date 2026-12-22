from __future__ import annotations
import platform
import subprocess
from importlib import metadata
from pathlib import Path

def _git(root: Path, *args):
    try:
        result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    except FileNotFoundError:
        return None
    return result.stdout.strip() if result.returncode == 0 else None

def dataset_version(root: Path) -> dict:
    """Identify the dataset by git commit, and say whether its files were changed locally."""
    top = _git(root, "rev-parse", "--show-toplevel")
    # A dataset without its own repository must not report the commit of a folder above it.
    if top is None or Path(top).resolve() != root.resolve():
        return {"commit": None, "modified": None}
    status = _git(root, "status", "--porcelain")
    return {"commit": _git(root, "rev-parse", "HEAD"), "modified": None if status is None else bool(status)}

def environment() -> dict:
    versions = {"python": platform.python_version()}
    for name in ("rich", "matplotlib"):
        versions[name] = metadata.version(name)
    return versions
