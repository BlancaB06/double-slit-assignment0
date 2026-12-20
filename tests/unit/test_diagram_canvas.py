import os
import pytest
from PySide6.QtWidgets import QApplication
from gui.diagram_canvas import DoubleSlitDiagramCanvas

import math
import pytest
from PySide6.QtWidgets import QMessageBox

from gui.main_window import MainWindow
@pytest.fixture(scope="module")
def qapp():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    return app


def test_diagram_canvas_renders_and_handles_edge_inputs(qapp):
    canvas = DoubleSlitDiagramCanvas()
    canvas.resize(400, 300)

    canvas.set_simulation_data(
        wavelength_m=532e-9,
        slit_separation_m=100e-6,
        intensities=[0.0, 0.5, 1.0, 0.5, 0.0],
    )
    pixmap = canvas.grab()
    assert not pixmap.isNull()

    canvas.set_simulation_data(
        wavelength_m=532e-9,
        slit_separation_m=100e-6,
        intensities=[],
    )
    assert not canvas.grab().isNull()

def test_diagram_canvas_guards_nan_and_zero_parameters(qapp):
    canvas = DoubleSlitDiagramCanvas()
    canvas.resize(400, 300)

    # Zero / negative physics parameters should not crash QPainter or raise unexpectedly.
    canvas.set_simulation_data(
        wavelength_m=0.0,
        slit_separation_m=0.0,
        intensities=[0.0, 1.0, 0.0],
    )
    assert not canvas.grab().isNull()

    # Non-finite values (NaN / inf) should be guarded rather than corrupting layout.
    canvas.set_simulation_data(
        wavelength_m=math.nan,
        slit_separation_m=math.inf,
        intensities=[math.nan, 1.0, math.inf],
    )
    assert not canvas.grab().isNull()


def test_mainwindow_tabs_and_run_simulation_update(qapp, monkeypatch):
    monkeypatch.setattr(QMessageBox, "critical", lambda *args, **kwargs: None)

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
        tabs = window.visualization_tabs
        assert tabs.count() == 2
        assert tabs.tabText(0) == "Intensity Profile (1D)"
        assert tabs.tabText(1) == "Wave Diagram"
        assert tabs.widget(0) is window.canvas
        assert tabs.widget(1) is window.diagram_canvas

        initial_status = window.status_label.text()
        assert initial_status.startswith("Peak intensity:")
        assert len(captured_calls) >= 1

        # Change parameters and re-run to verify both tabs' backing state refreshes.
        window.wavelength_nm.setValue(650.0)
        window.slit_sep_um.setValue(200.0)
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
        assert window.status_label.text().startswith("Peak intensity:")
    finally:
        window.close()