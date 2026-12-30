"""Main desktop window for the 3D Double-Slit Experiment Simulator."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from src.services.simulation_service import SimulationConfig, SimulationService

from .diagram_canvas import DoubleSlitDiagramCanvas
from .interference_canvas import InterferenceCanvas
from .scene_3d_canvas import Scene3DCanvas

DARK_QSS = """
QMainWindow, QWidget {
    background-color: #0f172a;
    color: #e2e8f0;
    font-family: Segoe UI, sans-serif;
}
QPushButton {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 7px 10px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #334155;
}
QComboBox, QCheckBox {
    padding: 4px;
}
QTabWidget::pane {
    border: 1px solid #1e293b;
}
"""


class MainWindow(QMainWindow):
    """Desktop GUI with sliders, quantum controls, and 3D double-slit scene."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("3D Double-Slit Experiment Simulator")
        self.resize(1220, 720)
        self.setStyleSheet(DARK_QSS)

        self.scene_3d = Scene3DCanvas()
        self.canvas_1d = InterferenceCanvas()
        self.diagram_2d = DoubleSlitDiagramCanvas()

        self.tabs = QTabWidget()
        self.tabs.addTab(self.scene_3d, "3D Simulation")
        self.tabs.addTab(self.canvas_1d, "Intensity (1D)")
        self.tabs.addTab(self.diagram_2d, "Schematic (2D)")

        self.status_label = QLabel("Ready.")

        # Sliders + value labels
        self.wavelength_slider, self.wavelength_lbl = self._make_slider(380, 750, 532, " nm")
        self.separation_slider, self.separation_lbl = self._make_slider(20, 400, 100, " µm")
        self.width_slider, self.width_lbl = self._make_slider(5, 120, 20, " µm")
        self.distance_slider, self.distance_lbl = self._make_slider(2, 50, 10, " dm")
        self.screen_width_slider, self.screen_width_lbl = self._make_slider(5, 80, 20, " mm")

        for slider in (
            self.wavelength_slider,
            self.separation_slider,
            self.width_slider,
            self.distance_slider,
            self.screen_width_slider,
        ):
            slider.valueChanged.connect(self._on_param_changed)

        self.source_combo = QComboBox()
        self.source_combo.addItem("Photon (visible color)", "photon")
        self.source_combo.addItem("Electron", "electron")
        self.source_combo.currentIndexChanged.connect(self._on_param_changed)

        self.display_combo = QComboBox()
        self.display_combo.addItem("Both (Wave + Particles)", "both")
        self.display_combo.addItem("Wave only", "wave")
        self.display_combo.addItem("Particles only", "particles")
        self.display_combo.currentIndexChanged.connect(self._on_param_changed)

        self.detector_chk = QCheckBox("Enable which-path detector")
        self.detector_chk.stateChanged.connect(self._on_param_changed)

        self.classical_chk = QCheckBox("Show classical comparison curve")
        self.classical_chk.setChecked(True)
        self.classical_chk.stateChanged.connect(self._on_param_changed)

        fire_btn = QPushButton("Fire 250 Particles")
        fire_btn.clicked.connect(self.fire_particles)

        clear_btn = QPushButton("Clear Hits")
        clear_btn.clicked.connect(self.clear_hits)

        reset_btn = QPushButton("Reset Defaults")
        reset_btn.clicked.connect(self.reset_defaults)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        form.setHorizontalSpacing(10)
        form.setVerticalSpacing(8)

        form.addRow(QLabel("<b>Double-Slit Controls</b>"))
        form.addRow("Wavelength (λ):", self._slider_widget(self.wavelength_slider, self.wavelength_lbl))
        form.addRow("Slit separation (d):", self._slider_widget(self.separation_slider, self.separation_lbl))
        form.addRow("Slit width (a):", self._slider_widget(self.width_slider, self.width_lbl))
        form.addRow("Screen distance (L):", self._slider_widget(self.distance_slider, self.distance_lbl))
        form.addRow("Screen width (W):", self._slider_widget(self.screen_width_slider, self.screen_width_lbl))

        form.addRow(QLabel("<b>Quantum Setup</b>"))
        form.addRow("Source:", self.source_combo)
        form.addRow("Display:", self.display_combo)
        form.addRow(self.detector_chk)
        form.addRow(self.classical_chk)
        form.addRow(fire_btn)
        form.addRow(clear_btn)
        form.addRow(reset_btn)
        form.addRow(self.status_label)

        panel = QWidget()
        panel.setLayout(form)

        scroll = QScrollArea()
        scroll.setWidget(panel)
        scroll.setWidgetResizable(True)
        scroll.setFixedWidth(330)

        layout = QHBoxLayout()
        layout.addWidget(scroll)
        layout.addWidget(self.tabs, stretch=1)

        root = QWidget()
        root.setLayout(layout)
        self.setCentralWidget(root)

        self.run_simulation()

    @staticmethod
    def _make_slider(min_v: int, max_v: int, init_v: int, suffix: str) -> tuple[QSlider, QLabel]:
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(min_v, max_v)
        slider.setValue(init_v)
        lbl = QLabel(f"{init_v}{suffix}")
        lbl.setProperty("suffix", suffix)
        return slider, lbl

    @staticmethod
    def _slider_widget(slider: QSlider, lbl: QLabel) -> QWidget:
        row = QWidget()
        hl = QHBoxLayout(row)
        hl.setContentsMargins(0, 0, 0, 0)
        hl.setSpacing(8)
        hl.addWidget(slider, stretch=1)
        lbl.setMinimumWidth(58)
        lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        hl.addWidget(lbl)
        return row

    def _sync_labels(self) -> None:
        pairs = [
            (self.wavelength_slider, self.wavelength_lbl, " nm"),
            (self.separation_slider, self.separation_lbl, " µm"),
            (self.width_slider, self.width_lbl, " µm"),
            (self.distance_slider, self.distance_lbl, " dm"),
            (self.screen_width_slider, self.screen_width_lbl, " mm"),
        ]
        for slider, lbl, suffix in pairs:
            lbl.setText(f"{slider.value()}{suffix}")

    def build_config(self) -> SimulationConfig:
        return SimulationConfig(
            wavelength_m=self.wavelength_slider.value() * 1e-9,
            slit_separation_m=self.separation_slider.value() * 1e-6,
            slit_width_m=self.width_slider.value() * 1e-6,
            screen_distance_m=self.distance_slider.value() * 0.1,
            screen_half_width_m=self.screen_width_slider.value() * 0.5e-3,
            num_samples=301,
            source_mode=str(self.source_combo.currentData()),
            display_mode=str(self.display_combo.currentData()),
            which_path_detector=self.detector_chk.isChecked(),
            show_classical_curve=self.classical_chk.isChecked(),
        )

    def _on_param_changed(self) -> None:
        self._sync_labels()
        self.run_simulation()

    def run_simulation(self) -> None:
        try:
            config = self.build_config()
            service = SimulationService(config)
            xs, active, classical = service.compute_profiles()

            self.scene_3d.set_scene_data(
                wavelength_m=config.wavelength_m,
                half_width_m=config.screen_half_width_m,
                slit_separation_m=config.slit_separation_m,
                slit_width_m=config.slit_width_m,
                positions_x=xs,
                active_intensity=active,
                classical_intensity=classical,
                source_mode=config.source_mode,
                display_mode=config.display_mode,
                show_classical=config.show_classical_curve,
            )
            self.canvas_1d.set_profile(xs, active)
            self.diagram_2d.set_simulation_data(
                wavelength_m=config.wavelength_m,
                slit_separation_m=config.slit_separation_m,
                intensities=active,
            )
            self.status_label.setText(f"Peak I: {max(active):.4f}")
        except (ValueError, TypeError) as exc:
            QMessageBox.critical(self, "Invalid parameters", str(exc))

    def fire_particles(self) -> None:
        try:
            config = self.build_config()
            service = SimulationService(config)
            new_hits = service.fire_particles(count=250)
            self.scene_3d.add_hits(new_hits)
            self.status_label.setText("Fired 250 particles.")
        except (ValueError, TypeError) as exc:
            QMessageBox.critical(self, "Invalid parameters", str(exc))

    def clear_hits(self) -> None:
        self.scene_3d.clear_hits()
        self.status_label.setText("Hits cleared.")

    def reset_defaults(self) -> None:
        self.wavelength_slider.setValue(532)
        self.separation_slider.setValue(100)
        self.width_slider.setValue(20)
        self.distance_slider.setValue(10)
        self.screen_width_slider.setValue(20)
        self.source_combo.setCurrentIndex(0)
        self.display_combo.setCurrentIndex(0)
        self.detector_chk.setChecked(False)
        self.classical_chk.setChecked(True)
        self.scene_3d.reset_camera()
        self._sync_labels()
        self.run_simulation()
        self.status_label.setText("Defaults restored.")