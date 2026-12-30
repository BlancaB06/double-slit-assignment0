"""Headless UI tests for DoubleSlitDiagramCanvas and 3D-enabled MainWindow."""

from __future__ import annotations

import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication, QMessageBox

from src.gui.diagram_canvas import DoubleSlitDiagramCanvas
from src.gui.main_window import MainWindow


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_diagram_canvas_renders_and_handles_edge_inputs(qapp: QApplication) -> None:
    canvas = DoubleSlitDiagramCanvas()
    canvas.resize(400, 300)

    canvas.set_simulation_data(
        wavelength_m=532e-9,
        slit_separation_m=100e-6,
        intensities=[0.0, 0.5, 1.0, 0.5, 0.0],
    )
    assert not canvas.grab().isNull()

    canvas.set_simulation_data(
        wavelength_m=532e-9,
        slit_separation_m=100e-6,
        intensities=[],
    )
    assert not canvas.grab().isNull()


def test_diagram_canvas_guards_nan_and_zero_parameters(qapp: QApplication) -> None:
    canvas = DoubleSlitDiagramCanvas()
    canvas.resize(400, 300)

    canvas.set_simulation_data(
        wavelength_m=0.0,
        slit_separation_m=0.0,
        intensities=[0.0, 1.0, 0.0],
    )
    assert not canvas.grab().isNull()

    canvas.set_simulation_data(
        wavelength_m=math.nan,
        slit_separation_m=math.inf,
        intensities=[math.nan, 1.0, math.inf],
    )
    assert not canvas.grab().isNull()


def test_mainwindow_tabs_and_run_simulation_update(
    qapp: QApplication, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(QMessageBox, "critical", staticmethod(lambda *args, **kwargs: None))

    captured_calls: list[dict] = []
    original_set_data = DoubleSlitDiagramCanvas.set_simulation_data

    def spy_set_simulation_data(self, *args, **kwargs):
        captured_calls.append({"args": args, "kwargs": kwargs})
        return original_set_data(self, *args, **kwargs)

    monkeypatch.setattr(
        DoubleSlitDiagramCanvas, "set_simulation_data", spy_set_simulation_data
    )

    window = MainWindow()
    try:
        tabs = window.tabs
        assert tabs.count() == 3
        assert tabs.tabText(0) == "3D Simulation"
        assert tabs.tabText(1) == "Intensity (1D)"
        assert tabs.tabText(2) == "Schematic (2D)"
        assert tabs.widget(0) is window.scene_3d
        assert tabs.widget(1) is window.canvas_1d
        assert tabs.widget(2) is window.diagram_2d

        assert window.status_label.text().startswith("Peak I:")
        assert len(captured_calls) >= 1

        window.wavelength_slider.setValue(650)
        window.separation_slider.setValue(200)
        window.run_simulation()

        last_call = captured_calls[-1]
        kwargs = last_call["kwargs"]
        args = last_call["args"]

        wavelength_m = kwargs.get("wavelength_m", args[0] if len(args) > 0 else None)
        slit_sep_m = kwargs.get(
            "slit_separation_m", args[1] if len(args) > 1 else None
        )
        intensities = kwargs.get("intensities", args[2] if len(args) > 2 else None)

        assert wavelength_m == pytest.approx(650e-9)
        assert slit_sep_m == pytest.approx(200e-6)
        assert intensities is not None and len(intensities) > 0
        assert window.status_label.text().startswith("Peak I:")
    finally:
        window.close()
