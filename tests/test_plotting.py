import matplotlib
import pytest

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from poetry_mining.plotting import save_figure


def test_save_figure_writes_png_and_closes(tmp_path):
    fig, ax = plt.subplots(figsize=(2, 1))
    ax.set_title("حافظ")
    path = save_figure(fig, tmp_path / "new" / "chart.png")
    assert path.read_bytes().startswith(b"\x89PNG")
    assert not plt.fignum_exists(fig.number)


def test_save_figure_rejects_other_formats(tmp_path):
    fig = plt.figure()
    with pytest.raises(ValueError, match="PNG"):
        save_figure(fig, tmp_path / "chart.pdf")
    plt.close(fig)
