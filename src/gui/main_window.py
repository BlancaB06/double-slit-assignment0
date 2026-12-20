from __future__ import annotations

from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from services.simulation_service import SimulationConfig, SimulationService
from .interference_canvas import InterferenceCanvas

class MainWindow(QMainWindow):
    """Desktop GUI for configuring and running double-slit simulations."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Double-Slit Experiment Simulation")
        self.resize(980, 520)

        self.canvas = InterferenceCanvas()
        self.status_label = QLabel("Ready")

       