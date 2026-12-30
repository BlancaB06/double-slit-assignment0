"""3D double-slit scene widget with animated particles, wave arcs, and screen."""

from __future__ import annotations

import math
import random

from PySide6.QtCore import QPointF, QTimer, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QMouseEvent,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
    QWheelEvent,
)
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
        self._pitch_deg: float = 20.0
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
        self._pitch_deg = 20.0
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

        cam_dist = 7.6
        factor = cam_dist / max(1.8, cam_dist + z2)
        return QPointF(cx + x1 * scale * factor * self._zoom, cy - y2 * scale * factor * self._zoom)

    def _is_in_frustum(self, pt: QPointF, w: float, h: float, margin: float = 24.0) -> bool:
        return (
            -margin <= pt.x() <= w + margin
            and -margin <= pt.y() <= h + margin
        )

    def _draw_quad(self, painter: QPainter, pts: list[QPointF], pen: QPen, fill) -> None:
        painter.setPen(pen)
        painter.setBrush(fill)
        painter.drawPolygon(QPolygonF(pts))

    def _draw_label(self, painter: QPainter, pt: QPointF, text: str, w: float, h: float) -> None:
        if not self._is_in_frustum(pt, w, h, margin=12.0):
            return
        font = QFont(painter.font())
        font.setPixelSize(10)
        painter.setFont(font)
        painter.setPen(QColor(148, 163, 184, 195))
        painter.drawText(QPointF(pt.x() + 6.0, pt.y() - 6.0), text)

    def _draw_optical_bench(
        self, painter: QPainter, cx: float, cy: float, scale: float, half_w: float
    ) -> None:
        floor_y = -0.68
        z_min, z_max = -2.1, 1.45

        for i in range(-4, 5):
            x = (i / 4.0) * half_w * 1.15
            p0 = self._project(x, floor_y, z_min, cx, cy, scale)
            p1 = self._project(x, floor_y, z_max, cx, cy, scale)
            alpha = 34 if i % 2 == 0 else 18
            painter.setPen(QPen(QColor(148, 163, 184, alpha), 1.0))
            painter.drawLine(p0, p1)

        for k in range(-6, 7):
            z = z_min + (k + 6) / 12.0 * (z_max - z_min)
            p0 = self._project(-half_w * 1.15, floor_y, z, cx, cy, scale)
            p1 = self._project(half_w * 1.15, floor_y, z, cx, cy, scale)
            alpha = 28 if k % 3 == 0 else 14
            painter.setPen(QPen(QColor(148, 163, 184, alpha), 1.0))
            painter.drawLine(p0, p1)

    def paintEvent(self, event) -> None:  # noqa: N802
        del event
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

            w = float(self.width())
            h = float(self.height())
            cx = w * 0.50
            cy = h * 0.56
            scale = min(w, h) * 0.42

            bg = QRadialGradient(QPointF(cx, cy * 0.85), max(w, h) * 0.72)
            bg.setColorAt(0.0, QColor("#111b33"))
            bg.setColorAt(0.6, QColor("#090f1d"))
            bg.setColorAt(1.0, QColor("#050811"))
            painter.fillRect(self.rect(), bg)

            beam_color = (
                QColor("#38bdf8")
                if self._source_mode == "electron"
                else wavelength_to_color(self._wavelength_nm)
            )
            beam_soft = QColor(beam_color)
            beam_soft.setAlpha(44)
            beam_rim = QColor(beam_color)
            beam_rim.setAlpha(155)

            z_slit = -0.75
            z_screen = 0.95
            z_source = -1.25
            half_w = 1.15
            half_h = 0.48
            s_center = self._slit_sep_norm * half_w
            s_half = max(0.04, self._slit_width_norm * half_w)

            self._draw_optical_bench(painter, cx, cy, scale, half_w)

            # Optical axis (dotted) & compact collimator ring
            axis_p0 = self._project(0.0, 0.0, z_source, cx, cy, scale)
            axis_p1 = self._project(0.0, 0.0, z_screen, cx, cy, scale)
            axis_pen = QPen(QColor(148, 163, 184, 90), 1.0, Qt.PenStyle.DotLine)
            painter.setPen(axis_pen)
            painter.drawLine(axis_p0, axis_p1)

            col_z = -1.04
            col_pts = [
                self._project(-0.14, -0.14, col_z, cx, cy, scale),
                self._project(0.14, -0.14, col_z, cx, cy, scale),
                self._project(0.14, 0.14, col_z, cx, cy, scale),
                self._project(-0.14, 0.14, col_z, cx, cy, scale),
            ]
            painter.setPen(QPen(QColor(148, 163, 184, 125), 1.0))
            painter.setBrush(QColor(30, 41, 59, 80))
            painter.drawPolygon(QPolygonF(col_pts))

            # Source emitter indicator (only when inside frustum)
            src_pt = self._project(0.0, 0.0, z_source, cx, cy, scale)
            if self._is_in_frustum(src_pt, w, h, margin=16.0):
                src_glow = QRadialGradient(src_pt, 16.0 * self._zoom)
                src_glow.setColorAt(
                    0.0, QColor(beam_color.red(), beam_color.green(), beam_color.blue(), 165)
                )
                src_glow.setColorAt(
                    1.0, QColor(beam_color.red(), beam_color.green(), beam_color.blue(), 0)
                )
                painter.setPen(Qt.NoPen)
                painter.setBrush(src_glow)
                painter.drawEllipse(src_pt, 16.0 * self._zoom, 16.0 * self._zoom)
                painter.setBrush(QColor("#f8fafc"))
                painter.drawEllipse(src_pt, 2.8, 2.8)

            # Volumetric diffraction cones from both slits to screen
            if self._display_mode in ("both", "wave"):
                for sign in (-1.0, 1.0):
                    slit_x = sign * s_center
                    cone_pts = [
                        self._project(slit_x - s_half * 0.6, -half_h * 0.35, z_slit, cx, cy, scale),
                        self._project(slit_x + s_half * 0.6, -half_h * 0.35, z_slit, cx, cy, scale),
                        self._project(half_w * 0.85, half_h * 0.55, z_screen, cx, cy, scale),
                        self._project(-half_w * 0.85, half_h * 0.55, z_screen, cx, cy, scale),
                    ]
                    cone_grad = QLinearGradient(cone_pts[0], cone_pts[2])
                    cone_grad.setColorAt(
                        0.0, QColor(beam_color.red(), beam_color.green(), beam_color.blue(), 38)
                    )
                    cone_grad.setColorAt(
                        1.0, QColor(beam_color.red(), beam_color.green(), beam_color.blue(), 6)
                    )
                    self._draw_quad(painter, cone_pts, Qt.PenStyle.NoPen, cone_grad)

            # 1. Barrier plane with two slits (acrylic glass look)
            segments = [
                (-half_w, -s_center - s_half),
                (-s_center + s_half, s_center - s_half),
                (s_center + s_half, half_w),
            ]
            barrier_pen = QPen(QColor(203, 213, 225, 120), 1.15)
            for x0, x1 in segments:
                if x1 > x0:
                    quad = [
                        self._project(x0, -half_h, z_slit, cx, cy, scale),
                        self._project(x1, -half_h, z_slit, cx, cy, scale),
                        self._project(x1, half_h, z_slit, cx, cy, scale),
                        self._project(x0, half_h, z_slit, cx, cy, scale),
                    ]
                    glass = QLinearGradient(quad[0], quad[2])
                    glass.setColorAt(0.0, QColor(51, 65, 85, 135))
                    glass.setColorAt(1.0, QColor(15, 23, 42, 95))
                    self._draw_quad(painter, quad, barrier_pen, glass)

            # Slit rim highlights
            painter.setPen(QPen(beam_rim, 1.5))
            for sign in (-1.0, 1.0):
                sx = sign * s_center
                for edge in (sx - s_half, sx + s_half):
                    painter.drawLine(
                        self._project(edge, -half_h, z_slit, cx, cy, scale),
                        self._project(edge, half_h, z_slit, cx, cy, scale),
                    )

            # 2. Detection screen plane
            screen_quad = [
                self._project(-half_w, -half_h, z_screen, cx, cy, scale),
                self._project(half_w, -half_h, z_screen, cx, cy, scale),
                self._project(half_w, half_h, z_screen, cx, cy, scale),
                self._project(-half_w, half_h, z_screen, cx, cy, scale),
            ]
            screen_grad = QLinearGradient(screen_quad[0], screen_quad[2])
            screen_grad.setColorAt(0.0, QColor(15, 23, 42, 175))
            screen_grad.setColorAt(1.0, QColor(2, 6, 23, 145))
            self._draw_quad(painter, screen_quad, QPen(QColor(148, 163, 184, 130), 1.2), screen_grad)

            # Interference fringe band along screen mid-plane
            if self._display_mode in ("both", "wave") and self._active:
                max_i = max(max(self._active), max(self._classical, default=0.0), 1e-9)
                n_bins = min(len(self._active), 96)
                if n_bins > 1:
                    step = (len(self._active) - 1) / float(n_bins - 1)
                    for b in range(n_bins - 1):
                        i0 = int(round(b * step))
                        i1 = int(round((b + 1) * step))
                        x0_m = self._positions_x[i0] if i0 < len(self._positions_x) else 0.0
                        x1_m = self._positions_x[i1] if i1 < len(self._positions_x) else 0.0
                        xn0 = (x0_m / self._half_width_m) * half_w
                        xn1 = (x1_m / self._half_width_m) * half_w
                        inten = 0.5 * (self._active[i0] + self._active[i1]) / max_i
                        band_alpha = int(8 + 95 * max(0.0, min(1.0, inten)))
                        band_pts = [
                            self._project(xn0, -half_h * 0.65, z_screen, cx, cy, scale),
                            self._project(xn1, -half_h * 0.65, z_screen, cx, cy, scale),
                            self._project(xn1, half_h * 0.65, z_screen, cx, cy, scale),
                            self._project(xn0, half_h * 0.65, z_screen, cx, cy, scale),
                        ]
                        self._draw_quad(
                            painter,
                            band_pts,
                            Qt.PenStyle.NoPen,
                            QColor(
                                beam_color.red(), beam_color.green(), beam_color.blue(), band_alpha
                            ),
                        )

            # 3. Wave envelope & intensity curves on screen
            if self._display_mode in ("both", "wave") and self._active:
                max_i = max(max(self._active), max(self._classical, default=0.0), 1e-9)
                wave_pts: list[QPointF] = []
                base_pts: list[QPointF] = []
                class_pts: list[QPointF] = []
                for i, x_m in enumerate(self._positions_x):
                    x_norm = (x_m / self._half_width_m) * half_w
                    h_act = (self._active[i] / max_i) * 0.42
                    base_pts.append(self._project(x_norm, -half_h, z_screen, cx, cy, scale))
                    wave_pts.append(self._project(x_norm, -half_h + h_act, z_screen, cx, cy, scale))
                    if self._show_classical and i < len(self._classical):
                        h_cls = (self._classical[i] / max_i) * 0.42
                        class_pts.append(
                            self._project(x_norm, -half_h + h_cls, z_screen, cx, cy, scale)
                        )

                if len(wave_pts) > 1:
                    fill_path = QPainterPath()
                    fill_path.moveTo(base_pts[0])
                    for pt in wave_pts:
                        fill_path.lineTo(pt)
                    fill_path.lineTo(base_pts[-1])
                    fill_path.closeSubpath()
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(beam_soft)
                    painter.drawPath(fill_path)

                    curve_pen = QPen(beam_color, 2.2)
                    curve_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                    curve_pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
                    painter.setPen(curve_pen)
                    for i in range(len(wave_pts) - 1):
                        painter.drawLine(wave_pts[i], wave_pts[i + 1])

                if self._show_classical and len(class_pts) > 1:
                    cls_pen = QPen(QColor("#f59e0b"), 1.5, Qt.PenStyle.DashLine)
                    painter.setPen(cls_pen)
                    for i in range(len(class_pts) - 1):
                        painter.drawLine(class_pts[i], class_pts[i + 1])

            # 4. Accumulated particle hits on screen
            if self._display_mode in ("both", "particles") and self._hits_x:
                hit_halo = QColor(beam_color)
                hit_halo.setAlpha(65)
                hit_core = QColor("#f8fafc")
                hit_core.setAlpha(225)
                for x_norm, y_jit in zip(self._hits_x, self._hit_y_jitter):
                    pt = self._project(x_norm * half_w, y_jit * half_h, z_screen, cx, cy, scale)
                    painter.setPen(Qt.NoPen)
                    painter.setBrush(hit_halo)
                    painter.drawEllipse(pt, 3.6, 3.6)
                    painter.setBrush(hit_core)
                    painter.drawEllipse(pt, 1.6, 1.6)

            # 5. Flying particles from source -> slit -> screen
            if self._display_mode in ("both", "particles") and self._flying_particles:
                for t, x_target, y_target, slit_sign in self._flying_particles:
                    slit_x = slit_sign * s_center
                    if t < 0.45:
                        u = t / 0.45
                        z_p = z_source + (z_slit - z_source) * u
                        x_p = slit_x * u
                        y_p = 0.0
                    else:
                        u = (t - 0.45) / 0.55
                        z_p = z_slit + (z_screen - z_slit) * u
                        x_p = slit_x + (x_target * half_w - slit_x) * u
                        y_p = y_target * half_h * u
                    pt = self._project(x_p, y_p, z_p, cx, cy, scale)
                    painter.setPen(Qt.NoPen)
                    painter.setBrush(beam_soft)
                    painter.drawEllipse(pt, 5.5, 5.5)
                    painter.setBrush(QColor("#f8fafc"))
                    painter.drawEllipse(pt, 2.6, 2.6)

            # Discrete plane labels (10px, slate)
            self._draw_label(
                painter,
                self._project(-half_w * 0.85, half_h, z_source, cx, cy, scale),
                "Source",
                w,
                h,
            )
            self._draw_label(
                painter,
                self._project(-half_w * 0.85, half_h, z_slit, cx, cy, scale),
                "Slits",
                w,
                h,
            )
            self._draw_label(
                painter,
                self._project(-half_w * 0.85, half_h, z_screen, cx, cy, scale),
                "Detector",
                w,
                h,
            )

            # Minimalist research HUD
            hud_font = QFont(painter.font())
            hud_font.setPixelSize(12)
            painter.setFont(hud_font)
            painter.setPen(QColor("#e2e8f0"))
            painter.drawText(
                14,
                24,
                f"3D Double-Slit  |  Hits: {len(self._hits_x)}  |  Drag: rotate  |  Scroll: zoom",
            )
            painter.setPen(QColor("#94a3b8"))
            painter.drawText(
                14,
                44,
                f"Source: {self._source_mode.capitalize()} ({self._wavelength_nm:.0f} nm)  |  "
                f"Yaw: {self._yaw_deg:.0f}°  Pitch: {self._pitch_deg:.0f}°",
            )
        finally:
            painter.end()