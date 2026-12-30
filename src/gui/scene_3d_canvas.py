"""3D double-slit scene widget with animated particles, wave arcs, and screen."""

from __future__ import annotations

import math
import random

from PySide6.QtCore import QPointF, QTimer, Qt
from PySide6.QtGui import QColor, QMouseEvent, QPainter, QPen, QWheelEvent
from PySide6.QtWidgets import QWidget

from .diagram_canvas import wavelength_to_color


class Scene3DCanvas(QWidget):
    """Renders a 3D double-slit barrier, screen, wave envelopes, and particles."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._positions_x: list[float] = []
        self._active: list[float] = []
        self._classical: list[float] = []
        self._hits_x: list[float] = []
        self._hit_y_jitter: list[float] = []
        self._flying_particles: list[list[float]] = []  # [t, x_target, y_target, slit_sign]

        self._wavelength_nm: float = 532.0
        self._source_mode: str = "photon"
        self._display_mode: str = "both"
        self._show_classical: bool = True
        self._slit_sep_norm: float = 0.22
        self._slit_width_norm: float = 0.06
        self._half_width_m: float = 0.02

        self._yaw_deg: float = -28.0
        self._pitch_deg: float = 22.0
        self._zoom: float = 1.0
        self._last_mouse: QPointF | None = None
        self._rng = random.Random(42)

        self._timer = QTimer(self)
        self._timer.setInterval(24)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

        self.setMinimumSize(680, 460)

    def set_scene_data(
        self,
        wavelength_m: float,
        half_width_m: float,
        slit_separation_m: float,
        slit_width_m: float,
        positions_x: list[float],
        active_intensity: list[float],
        classical_intensity: list[float],
        source_mode: str,
        display_mode: str,
        show_classical: bool,
    ) -> None:
        self._wavelength_nm = wavelength_m * 1e9
        self._half_width_m = max(1e-9, half_width_m)
        self._slit_sep_norm = max(0.06, min(0.45, slit_separation_m / (2.0 * self._half_width_m)))
        self._slit_width_norm = max(0.02, min(0.14, slit_width_m / (2.0 * self._half_width_m)))
        self._positions_x = list(positions_x)
        self._active = list(active_intensity)
        self._classical = list(classical_intensity)
        self._source_mode = source_mode
        self._display_mode = display_mode
        self._show_classical = show_classical
        self.update()

    def add_hits(self, new_hits_x: list[float]) -> None:
        for x_m in new_hits_x:
            x_norm = max(-1.0, min(1.0, x_m / self._half_width_m))
            y_jitter = self._rng.uniform(-0.42, 0.42)
            slit_sign = -1.0 if self._rng.random() < 0.5 else 1.0
            self._hits_x.append(x_norm)
            self._hit_y_jitter.append(y_jitter)
            self._flying_particles.append([0.0, x_norm, y_jitter, slit_sign])
        self.update()

    def clear_hits(self) -> None:
        self._hits_x.clear()
        self._hit_y_jitter.clear()
        self._flying_particles.clear()
        self.update()

    def reset_camera(self) -> None:
        self._yaw_deg = -28.0
        self._pitch_deg = 22.0
        self._zoom = 1.0
        self.update()

    def _tick(self) -> None:
        if not self._flying_particles:
            return
        still_flying: list[list[float]] = []
        for p in self._flying_particles:
            p[0] += 0.055
            if p[0] < 1.0:
                still_flying.append(p)
        self._flying_particles = still_flying
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._last_mouse = event.position()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._last_mouse is None or not (event.buttons() & Qt.MouseButton.LeftButton):
            return
        delta = event.position() - self._last_mouse
        self._last_mouse = event.position()
        self._yaw_deg = max(-75.0, min(75.0, self._yaw_deg + delta.x() * 0.45))
        self._pitch_deg = max(-10.0, min(65.0, self._pitch_deg + delta.y() * 0.45))
        self.update()

    def wheelEvent(self, event: QWheelEvent) -> None:  # noqa: N802
        steps = event.angleDelta().y() / 120.0
        self._zoom = max(0.6, min(1.8, self._zoom + steps * 0.1))
        self.update()

    def _project(self, x: float, y: float, z: float, cx: float, cy: float, scale: float) -> QPointF:
        yaw = math.radians(self._yaw_deg)
        pitch = math.radians(self._pitch_deg)

        x1 = x * math.cos(yaw) - z * math.sin(yaw)
        z1 = x * math.sin(yaw) + z * math.cos(yaw)

        y2 = y * math.cos(pitch) - z1 * math.sin(pitch)
        z2 = y * math.sin(pitch) + z1 * math.cos(pitch)

        fov = 4.5
        factor = fov / max(1.3, fov + z2)
        return QPointF(cx + x1 * scale * factor * self._zoom, cy - y2 * scale * factor * self._zoom)

    def _draw_quad(self, painter: QPainter, pts: list[QPointF], pen: QPen, fill: QColor) -> None:
        painter.setPen(pen)
        painter.setBrush(fill)
        painter.drawPolygon(pts)

    def paintEvent(self, event) -> None:  # noqa: N802
        del event
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.fillRect(self.rect(), QColor("#0b1120"))

            w = float(self.width())
            h = float(self.height())
            cx = w * 0.52
            cy = h * 0.58
            scale = min(w, h) * 0.65

            beam_color = (
                QColor("#38bdf8")
                if self._source_mode == "electron"
                else wavelength_to_color(self._wavelength_nm)
            )
            frame_pen = QPen(QColor("#94a3b8"), 1.3)

            # 1. Barrier plane with two slits at z = -0.75
            z_slit = -0.75
            half_w = 1.15
            half_h = 0.48
            s_center = self._slit_sep_norm * half_w
            s_half = max(0.04, self._slit_width_norm * half_w)

            segments = [
                (-half_w, -s_center - s_half),
                (-s_center + s_half, s_center - s_half),
                (s_center + s_half, half_w),
            ]
            barrier_fill = QColor(30, 41, 59, 130)
            for x0, x1 in segments:
                if x1 > x0:
                    quad = [
                        self._project(x0, -half_h, z_slit, cx, cy, scale),
                        self._project(x1, -half_h, z_slit, cx, cy, scale),
                        self._project(x1, half_h, z_slit, cx, cy, scale),
                        self._project(x0, half_h, z_slit, cx, cy, scale),
                    ]
                    self._draw_quad(painter, quad, frame_pen, barrier_fill)

            # 2. Detection screen plane at z = +0.95
            z_screen = 0.95
            screen_quad = [
                self._project(-half_w, -half_h, z_screen, cx, cy, scale),
                self._project(half_w, -half_h, z_screen, cx, cy, scale),
                self._project(half_w, half_h, z_screen, cx, cy, scale),
                self._project(-half_w, half_h, z_screen, cx, cy, scale),
            ]
            self._draw_quad(painter, screen_quad, frame_pen, QColor(15, 23, 42, 160))

            # 3. Wave envelope & intensity curves on screen
            if self._display_mode in ("both", "wave") and self._active:
                max_i = max(max(self._active), max(self._classical, default=0.0), 1e-9)
                wave_pts: list[QPointF] = []
                class_pts: list[QPointF] = []
                n = len(self._positions_x)
                for i, x_m in enumerate(self._positions_x):
                    x_norm = (x_m / self._half_width_m) * half_w
                    h_act = (self._active[i] / max_i) * 0.42
                    wave_pts.append(self._project(x_norm, -half_h + h_act, z_screen, cx, cy, scale))
                    if self._show_classical and i < len(self._classical):
                        h_cls = (self._classical[i] / max_i) * 0.42
                        class_pts.append(
                            self._project(x_norm, -half_h + h_cls, z_screen, cx, cy, scale)
                        )

                painter.setPen(QPen(beam_color, 2.2))
                for i in range(len(wave_pts) - 1):
                    painter.drawLine(wave_pts[i], wave_pts[i + 1])

                if self._show_classical and len(class_pts) > 1:
                    painter.setPen(QPen(QColor("#f59e0b"), 1.4, Qt.PenStyle.DashLine))
                    for i in range(len(class_pts) - 1):
                        painter.drawLine(class_pts[i], class_pts[i + 1])

            # 4. Accumulated particle hits on screen
            if self._display_mode in ("both", "particles") and self._hits_x:
                hit_color = QColor(beam_color)
                hit_color.setAlpha(210)
                painter.setPen(Qt.NoPen)
                painter.setBrush(hit_color)
                for x_norm, y_jit in zip(self._hits_x, self._hit_y_jitter):
                    pt = self._project(x_norm * half_w, y_jit * half_h, z_screen, cx, cy, scale)
                    painter.drawEllipse(pt, 2.2, 2.2)

            # 5. Flying particles from source (z=-1.65) -> slit -> screen
            if self._display_mode in ("both", "particles") and self._flying_particles:
                painter.setPen(Qt.NoPen)
                painter.setBrush(QColor("#f8fafc"))
                for t, x_target, y_target, slit_sign in self._flying_particles:
                    slit_x = slit_sign * s_center
                    if t < 0.45:
                        u = t / 0.45
                        z_p = -1.65 + (z_slit - (-1.65)) * u
                        x_p = slit_x * u
                        y_p = 0.0
                    else:
                        u = (t - 0.45) / 0.55
                        z_p = z_slit + (z_screen - z_slit) * u
                        x_p = slit_x + (x_target * half_w - slit_x) * u
                        y_p = y_target * half_h * u
                    pt = self._project(x_p, y_p, z_p, cx, cy, scale)
                    painter.drawEllipse(pt, 3.0, 3.0)

            painter.setPen(QColor("#cbd5e1"))
            painter.drawText(
                14,
                24,
                f"3D Double-Slit  |  Hits: {len(self._hits_x)}  |  Drag: rotate  |  Scroll: zoom",
            )
        finally:
            painter.end()