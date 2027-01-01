"""Importing a script runs nothing, but fails if it uses a name that no longer exists."""

import importlib.util

import matplotlib
import pytest

from poetry_mining.paths import PHASES, ROOT

matplotlib.use("Agg")

SCRIPTS = sorted((ROOT / "pipelines").glob("*/*.py"))


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda script: script.stem)
def test_script_can_be_imported_and_has_a_main(script):
    spec = importlib.util.spec_from_file_location(f"pipeline_{script.stem}", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert callable(module.main)


def test_scripts_are_in_a_phase_folder():
    assert SCRIPTS
    assert {script.parent.name for script in SCRIPTS} <= set(PHASES.values())
