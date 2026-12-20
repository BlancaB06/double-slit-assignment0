"""Headless-friendly UI tests for InterferenceCanvas and MainWindow."""

from __future__ import annotations

import os
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox

from src.gui.interference_canvas import InterferenceCanvas
from src.gui.main_window import MainWindow


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_interference_canvas_empty_and_populated(qapp: QApplication) -> None:
    canvas = InterferenceCanvas()
    canvas.resize(400, 200)
    canvas.repaint()

    positions = [-0.01, 0.0, 0.01]
    intensities = [1.0, 4.0, 1.0]
    canvas.set_profile(positions, intensities)
    canvas.repaint()

    assert canvas._positions == positions
    assert canvas._intensities == intensities


def test_main_window_build_config_and_run(qapp: QApplication) -> None:
    window = MainWindow()
    window.wavelength_nm.setValue(650.0)
    window.slit_sep_um.setValue(250.0)
    window.screen_dist_m.setValue(2.0)
    window.num_samples.setValue(101)

    config = window.build_config()
    assert config.wavelength_m == pytest.approx(650e-9)
    assert config.slit_separation_m == pytest.approx(250e-6)
    assert config.screen_distance_m == pytest.approx(2.0)
    assert config.num_samples == 101

    window.run_simulation()
    assert window.status_label.text().startswith("Peak intensity:")
    window.close()


def test_main_window_handles_invalid_config(
    qapp: QApplication, monkeypatch: pytest.MonkeyPatch
) -> None:
    window = MainWindow()
    called: list[str] = []

    def fake_critical(*args, **kwargs) -> None:
        called.append("critical")

    monkeypatch.setattr(QMessageBox, "critical", staticmethod(fake_critical))
    monkeypatch.setattr(window, "build_config", lambda: (_ for _ in ()).throw(ValueError("bad input")))

    window.run_simulation()
    assert called == ["critical"]
    window.close()