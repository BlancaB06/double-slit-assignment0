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