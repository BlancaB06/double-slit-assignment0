"""Custom QWidget canvas that renders the interference intensity curve."""

from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget
from PySide6.QtCore import QPointF, QRectF, Qt

class InterferenceCanvas(QWidget):
    """Draws a 1D intensity profile returned by SimulationService."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._positions: list[float] = []
        self._intensities: list[float] = []
        self.setMinimumSize(640, 320)

    def set_profile(self, positions: list[float], intensities: list[float]) -> None:
        self._positions = positions
        self._intensities = intensities
        self.update()

    def paintEvent(self, event) -> None:  # type: ignore[override]
        del event
        painter = QPainter(self)
        try:
            if not painter.isActive():
                return

            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.fillRect(self.rect(), QColor("#11161f"))

            if len(self._intensities) < 2:
                return

            margin = 36
            width = max(1, self.width() - 2 * margin)
            height = max(1, self.height() - 2 * margin)
            max_i = max(self._intensities) or 1.0

            # Axes
            painter.setPen(QPen(QColor("#475569"), 1))
            painter.drawLine(margin, margin + height, margin + width, margin + height)
            painter.drawLine(margin, margin, margin, margin + height)

            # Intensity curve
            painter.setPen(QPen(QColor("#38bdf8"), 2.2))
            n = len(self._intensities)
            prev: QPointF | None = None
            for i, intensity in enumerate(self._intensities):
                x = margin + (i / (n - 1)) * width
                y = margin + height - (intensity / max_i) * height
                pt = QPointF(x, y)
                if prev is not None:
                    painter.drawLine(prev, pt)
                prev = pt

            # Labels
            painter.setPen(QColor("#cbd5e1"))
            painter.drawText(margin, 20, "Double-Slit Intensity Profile I(x)")
            painter.drawText(margin + width - 90, margin + height + 24, "Screen x (m)")
            painter.drawText(
                QRectF(margin, margin + height + 8, 80, 24),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                "x_min",
            )
        finally:
            painter.end()
