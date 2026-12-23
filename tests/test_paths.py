import re

import pytest

from poetry_mining import paths


def test_root_is_the_repository():
    assert (paths.ROOT / "pyproject.toml").is_file()
    assert (paths.ROOT / "src" / "poetry_mining" / "paths.py").is_file()


def test_data_locations():
    assert paths.AUDIT_DB == paths.ROOT / "data/interim/audit/work/audit.sqlite3"
    assert paths.PROCESSED == paths.ROOT / "data/processed"


def test_phase_folders():
    assert paths.phase_dir(2) == paths.ROOT / "reports/phase-2-exploration"
    assert paths.figures_dir(2) == paths.phase_dir(2) / "figures"
    assert paths.tables_dir(2) == paths.phase_dir(2) / "tables"


def test_phase_folders_match_the_contributor_guide():
    guide = (paths.ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    table = re.findall(r"^\| (\d) \| `([^`]+)` \|$", guide, flags=re.MULTILINE)
    assert {int(number): name for number, name in table} == paths.PHASES


def test_unknown_phase_is_rejected():
    with pytest.raises(ValueError, match="no phase 9"):
        paths.phase_dir(9)
