"""Headless-friendly UI tests for InterferenceCanvas, Scene3DCanvas, and MainWindow."""

from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QMouseEvent, QPointingDevice, QWheelEvent
from PySide6.QtWidgets import QApplication, QMessageBox

from src.gui.interference_canvas import InterferenceCanvas
from src.gui.main_window import MainWindow
from src.gui.scene_3d_canvas import Scene3DCanvas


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


def test_scene_3d_canvas_state_camera_and_render(qapp: QApplication) -> None:
    canvas = Scene3DCanvas()
    canvas.resize(640, 420)

    xs = [-0.01, 0.0, 0.01]
    active = [0.5, 2.0, 0.5]
    classical = [1.0, 1.0, 1.0]
    canvas.set_scene_data(
        wavelength_m=532e-9,
        half_width_m=0.02,
        slit_separation_m=100e-6,
        slit_width_m=20e-6,
        positions_x=xs,
        active_intensity=active,
        classical_intensity=classical,
        source_mode="photon",
        display_mode="both",
        show_classical=True,
    )

    canvas.add_hits([-0.005, 0.005])
    assert len(canvas._hits_x) == 2
    assert len(canvas._flying_particles) == 2

    for _ in range(30):
        canvas._tick()
    assert len(canvas._flying_particles) == 0

    device = QPointingDevice.primaryPointingDevice()
    local_press = QPointF(100.0, 100.0)
    global_press = QPointF(canvas.mapToGlobal(QPoint(100, 100)))
    press = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        local_press,
        global_press,
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        device,
    )

    local_move = QPointF(160.0, 130.0)
    global_move = QPointF(canvas.mapToGlobal(QPoint(160, 130)))
    move = QMouseEvent(
        QMouseEvent.Type.MouseMove,
        local_move,
        global_move,
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        device,
    )
    canvas.mousePressEvent(press)
    canvas.mouseMoveEvent(move)
    assert canvas._yaw_deg != -28.0

    pos = QPointF(100.0, 100.0)
    global_pos = QPointF(canvas.mapToGlobal(QPoint(100, 100)))
    wheel = QWheelEvent(
        pos,
        global_pos,
        QPoint(0, 0),
        QPoint(0, 120),
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
        Qt.ScrollPhase.NoScrollPhase,
        False,
    )
    canvas.wheelEvent(wheel)
    assert canvas._zoom > 1.0

    canvas.reset_camera()
    assert canvas._yaw_deg == -28.0
    assert canvas._zoom == 1.0

    assert not canvas.grab().isNull()

    canvas.clear_hits()
    assert len(canvas._hits_x) == 0


def test_main_window_build_config_actions_and_reset(
    qapp: QApplication, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(QMessageBox, "critical", staticmethod(lambda *args, **kwargs: None))

    window = MainWindow()
    try:
        window.wavelength_slider.setValue(650)
        window.separation_slider.setValue(250)
        window.width_slider.setValue(30)
        window.distance_slider.setValue(20)
        window.screen_width_slider.setValue(40)
        window.source_combo.setCurrentIndex(1)
        window.display_combo.setCurrentIndex(1)
        window.detector_chk.setChecked(True)
        window.classical_chk.setChecked(False)

        config = window.build_config()
        assert config.wavelength_m == pytest.approx(650e-9)
        assert config.slit_separation_m == pytest.approx(250e-6)
        assert config.slit_width_m == pytest.approx(30e-6)
        assert config.screen_distance_m == pytest.approx(2.0)
        assert config.screen_half_width_m == pytest.approx(20e-3)
        assert config.source_mode == "electron"
        assert config.display_mode == "wave"
        assert config.which_path_detector is True
        assert config.show_classical_curve is False

        window.run_simulation()
        assert window.status_label.text().startswith("Peak I:")

        window.fire_particles()
        assert len(window.scene_3d._hits_x) == 250
        assert window.status_label.text() == "Fired 250 particles."

        window.clear_hits()
        assert len(window.scene_3d._hits_x) == 0
        assert window.status_label.text() == "Hits cleared."

        window.reset_defaults()
        assert window.wavelength_slider.value() == 532
        assert window.detector_chk.isChecked() is False
        assert window.status_label.text() == "Defaults restored."
    finally:
        window.close()


def test_main_window_handles_invalid_config(
    qapp: QApplication, monkeypatch: pytest.MonkeyPatch
) -> None:
    called: list[str] = []

    def fake_critical(*args, **kwargs) -> None:
        called.append("critical")

    monkeypatch.setattr(QMessageBox, "critical", staticmethod(fake_critical))

    window = MainWindow()
    try:
        monkeypatch.setattr(
            window,
            "build_config",
            lambda: (_ for _ in ()).throw(ValueError("bad input")),
        )
        window.run_simulation()
        window.fire_particles()
        assert called == ["critical", "critical"]
    finally:
        window.close()
