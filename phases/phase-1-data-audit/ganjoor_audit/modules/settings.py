from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class RunConfig:
    data_dir: Path
    output_dir: Path
    sample_size: int = 0
    sample_mode: str = "random"
    seed: int = 42
    commit_every: int = 500
    log_level: str = "INFO"

    @property
    def db_path(self) -> Path:
        return self.output_dir / "work" / "audit.sqlite3"

    @property
    def assets_dir(self) -> Path:
        return self.output_dir / "assets"

    @property
    def tables_dir(self) -> Path:
        return self.output_dir / "tables"

    @property
    def data_dir_out(self) -> Path:
        return self.output_dir / "data"
