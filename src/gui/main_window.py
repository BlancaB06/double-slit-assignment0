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
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from services.simulation_service import SimulationConfig, SimulationService
from .diagram_canvas import DoubleSlitDiagramCanvas
from .interference_canvas import InterferenceCanvas


class MainWindow(QMainWindow):
    """Desktop GUI for configuring and running double-slit simulations."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Double-Slit Experiment Simulation")
        self.resize(980, 520)

        self.canvas = InterferenceCanvas()
        self.diagram_canvas = DoubleSlitDiagramCanvas()

        self.visualization_tabs = QTabWidget()
        self.visualization_tabs.addTab(self.canvas, "Intensity Profile (1D)")
        self.visualization_tabs.addTab(self.diagram_canvas, "Wave Diagram")

        self.status_label = QLabel("Ready")

        self.wavelength_nm = QDoubleSpinBox()
        self.wavelength_nm.setRange(200.0, 1200.0)
        self.wavelength_nm.setValue(532.0)
        self.wavelength_nm.setSuffix(" nm")

        self.slit_sep_um = QDoubleSpinBox()
        self.slit_sep_um.setRange(1.0, 2000.0)
        self.slit_sep_um.setValue(100.0)
        self.slit_sep_um.setSuffix(" µm")

        self.screen_dist_m = QDoubleSpinBox()
        self.screen_dist_m.setRange(0.1, 10.0)
        self.screen_dist_m.setValue(1.0)
        self.screen_dist_m.setSuffix(" m")

        self.num_samples = QSpinBox()
        self.num_samples.setRange(11, 2001)
        self.num_samples.setValue(401)

        run_btn = QPushButton("Run Simulation")
        run_btn.clicked.connect(self.run_simulation)

        controls = QFormLayout()
        controls.addRow("Wavelength:", self.wavelength_nm)
        controls.addRow("Slit separation:", self.slit_sep_um)
        controls.addRow("Screen distance:", self.screen_dist_m)
        controls.addRow("Samples:", self.num_samples)
        controls.addRow(run_btn)
        controls.addRow(self.status_label)

        panel = QWidget()
        panel.setLayout(controls)
        panel.setFixedWidth(280)

        layout = QHBoxLayout()
        layout.addWidget(panel)
        layout.addWidget(self.visualization_tabs, stretch=1)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.run_simulation()

    def build_config(self) -> SimulationConfig:
        return SimulationConfig(
            wavelength_m=self.wavelength_nm.value() * 1e-9,
            slit_separation_m=self.slit_sep_um.value() * 1e-6,
            screen_distance_m=self.screen_dist_m.value(),
            num_samples=self.num_samples.value(),
        )

    def run_simulation(self) -> None:
        try:
            config = self.build_config()
            service = SimulationService(config)
            positions, intensities = service.compute_profile()
            self.canvas.set_profile(positions, intensities)
            self.diagram_canvas.set_simulation_data(
                wavelength_m=config.wavelength_m,
                slit_separation_m=config.slit_separation_m,
                intensities=intensities,
            )
            self.status_label.setText(f"Peak intensity: {max(intensities):.4f}")
        except ValueError as exc:
            QMessageBox.critical(self, "Invalid parameters", str(exc))