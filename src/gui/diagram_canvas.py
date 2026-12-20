"""2D schematic diagram widget for Young's double-slit experiment."""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QWidget


def wavelength_to_color(wavelength_nm: float) -> QColor:
    """Map a visible wavelength (nm) to an approximate QColor."""
    if wavelength_nm < 440.0:
        r, g, b = (440.0 - wavelength_nm) / 60.0, 0.0, 1.0
    elif wavelength_nm < 490.0:
        r, g, b = 0.0, (wavelength_nm - 440.0) / 50.0, 1.0
    elif wavelength_nm < 510.0:
        r, g, b = 0.0, 1.0, (510.0 - wavelength_nm) / 20.0
    elif wavelength_nm < 580.0:
        r, g, b = (wavelength_nm - 510.0) / 70.0, 1.0, 0.0
    elif wavelength_nm < 645.0:
        r, g, b = 1.0, (645.0 - wavelength_nm) / 65.0, 0.0
    else:
        r, g, b = 1.0, 0.0, 0.0

    if wavelength_nm < 420.0:
        factor = 0.35 + 0.65 * max(0.0, (wavelength_nm - 380.0) / 40.0)
    elif wavelength_nm > 700.0:
        factor = 0.35 + 0.65 * max(0.0, (750.0 - wavelength_nm) / 50.0)
    else:
        factor = 1.0

    factor = max(0.25, min(1.0, factor))
    return QColor.fromRgbF(
        max(0.0, min(1.0, r * factor)),
        max(0.0, min(1.0, g * factor)),
        max(0.0, min(1.0, b * factor)),
    )
class DoubleSlitDiagramCanvas(QWidget):
    """Draws a schematic 2D Young's double-slit diagram plus side intensity curve."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._wavelength_nm = 532.0
        self._slit_separation_um = 103.0
        self._intensities: list[float] = []
        self.setMinimumSize(640, 360)

    def set_simulation_data(
        self,
        wavelength_m: float,
        slit_separation_m: float,
        intensities: list[float],
    ) -> None:
        """Update diagram parameters and trigger a repaint."""
        self._wavelength_nm = wavelength_m * 1e9
        self._slit_separation_um = slit_separation_m * 1e6
        self._intensities = list(intensities)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.fillRect(self.rect(), Qt.white)

        w = float(self.width())
        h = float(self.height())
        if w < 200 or h < 160:
            return

        beam_color = wavelength_to_color(self._wavelength_nm)
        barrier_color = QColor("#12351b")

        # Title
        painter.setPen(QColor("#6b6b6b"))
        title_font = painter.font()
        title_font.setPointSize(13)
        painter.setFont(title_font)
        painter.drawText(
            QRectF(0, 8, w, 28),
            Qt.AlignHCenter,
            "Young's Double-Slit Experiment",
        )

        # Layout coordinates
        source_x = w * 0.04
        wall1_x = w * 0.14
        wall2_x = w * 0.45
        screen_x = w * 0.72
        screen_w = max(14.0, w * 0.032)
        curve_left = screen_x + screen_w + 16.0
        curve_w = max(48.0, w - curve_left - 24.0)

        top_y = h * 0.18
        bot_y = h * 0.80
        mid_y = (top_y + bot_y) * 0.5
        wall_pen = QPen(barrier_color, 5.0)

        # Light source (gradient block)
        src_rect = QRectF(source_x, mid_y - 18, wall1_x - source_x - 6, 36)
        grad = QLinearGradient(src_rect.topLeft(), src_rect.topRight())
        grad.setColorAt(0.0, beam_color.lighter(120))
        grad.setColorAt(1.0, beam_color.darker(120))
        painter.setPen(Qt.NoPen)
        painter.setBrush(grad)
        painter.drawRect(src_rect)

        # Single-slit barrier
        gap1 = 12.0
        painter.setPen(wall_pen)
        painter.drawLine(QPointF(wall1_x, top_y), QPointF(wall1_x, mid_y - gap1))
        painter.drawLine(QPointF(wall1_x, mid_y + gap1), QPointF(wall1_x, bot_y))

        # Double-slit barrier
        sep_px = max(28.0, min(95.0, self._slit_separation_um * 0.35))
        slit_half = 7.0
        s1_y = mid_y - sep_px * 0.5
        s2_y = mid_y + sep_px * 0.5

        for y0, y1 in (
            (top_y, s1_y - slit_half),
            (s1_y + slit_half, s2_y - slit_half),
            (s2_y + slit_half, bot_y),
        ):
            if y1 > y0:
                painter.drawLine(QPointF(wall2_x, y0), QPointF(wall2_x, y1))

        # Wavefront arcs
        arc_pen = QPen(beam_color, 1.5)
        painter.setPen(arc_pen)
        step = max(10.0, min(22.0, self._wavelength_nm / 32.0))

        max_r1 = wall2_x - wall1_x
        r = step
        while r < max_r1:
            painter.drawArc(QRectF(wall1_x - r, mid_y - r, 2 * r, 2 * r), -38 * 16, 76 * 16)
            r += step

        max_r2 = (screen_x - wall2_x) * 1.15
        for sy in (s1_y, s2_y):
            r = step * 0.75
            while r < max_r2:
                painter.drawArc(QRectF(wall2_x - r, sy - r, 2 * r, 2 * r), -42 * 16, 84 * 16)
                r += step

        # Screen fringes + side intensity profile
        samples = self._intensities or [
            (0.5 + 0.5 * math.cos((i - 100) * 0.14)) ** 2 for i in range(201)
        ]
        max_i = max(samples) if max(samples) > 0 else 1.0
        n = len(samples)

        painter.setPen(Qt.NoPen)
        painter.setBrush(barrier_color)
        painter.drawRect(QRectF(screen_x, top_y, screen_w, bot_y - top_y))

        span_h = bot_y - top_y
        band_h = span_h / n
        curve_points: list[QPointF] = []
        for idx, val in enumerate(samples):
            norm = max(0.0, min(1.0, val / max_i))
            y = top_y + (idx + 0.5) * band_h
            fringe = QColor(beam_color)
            fringe.setAlphaF(0.12 + 0.88 * norm)
            painter.setBrush(fringe)
            painter.drawRect(
                QRectF(screen_x + 2, y - band_h * 0.5, screen_w - 4, max(1.0, band_h))
            )
            curve_points.append(QPointF(curve_left + norm * curve_w, y))

        painter.setPen(QPen(beam_color.darker(120), 2.0))
        for i in range(len(curve_points) - 1):
            painter.drawLine(curve_points[i], curve_points[i + 1])

        # Labels
        small_font = painter.font()
        small_font.setPointSize(9)
        painter.setFont(small_font)
        painter.setPen(QColor("#333333"))
        painter.drawText(QRectF(source_x - 8, mid_y + 24, 70, 34), Qt.AlignCenter, "Light\nSource")
        painter.drawText(QRectF(wall2_x - 35, bot_y + 8, 70, 32), Qt.AlignCenter, "Two\nSlits")
        painter.drawText(
            QRectF(screen_x - 25, bot_y + 8, screen_w + 50, 32),
            Qt.AlignCenter,
            "Interference\nPattern",
        )
        painter.drawText(
            QRectF(curve_left, bot_y + 8, curve_w, 22),
            Qt.AlignCenter,
            "Intensity I(y)",
        )
