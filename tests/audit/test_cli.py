import pytest

from poetry_mining.audit import cli
from poetry_mining.paths import AUDIT_OUTPUT, DATASET


@pytest.mark.parametrize("arguments, folder", [([], "audit"), (["--sample", "5"], "audit-sample")])
def test_a_sample_never_replaces_the_full_run(monkeypatch, arguments, folder):
    runs = []
    monkeypatch.setattr(cli, "run_audit", runs.append)
    monkeypatch.setattr("sys.argv", ["ganjoor-audit", *arguments])
    cli.main()
    assert runs[0].output_dir == AUDIT_OUTPUT.with_name(folder).resolve()
    assert runs[0].data_dir == DATASET.resolve()
