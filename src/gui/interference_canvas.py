"""Custom QWidget canvas that renders the interference intensity curve."""

from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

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