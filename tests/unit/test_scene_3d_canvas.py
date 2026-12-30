"""Headless UI tests for Scene3DCanvas."""

from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QMouseEvent, QPointingDevice, QWheelEvent
from PySide6.QtWidgets import QApplication

from src.gui.scene_3d_canvas import Scene3DCanvas


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    return QApplication.instance() or QApplication([])


def test_scene_3d_state_camera_and_render(qapp: QApplication) -> None:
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