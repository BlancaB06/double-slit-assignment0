"""Validation and orchestration service for double-slit simulations."""

from __future__ import annotations

from dataclasses import dataclass

from src.math_framework.wave_optics import sample_screen_intensity


@dataclass(frozen=True)
class SimulationConfig:
    """Validated parameters for a double-slit simulation."""

    wavelength_m: float = 532e-9
    slit_separation_m: float = 1.0e-4
    screen_distance_m: float = 1.0
    screen_half_width_m: float = 0.02
    num_samples: int = 201
    amplitude: float = 1.0

    def __post_init__(self) -> None:
        if self.num_samples < 3:
            raise ValueError("num_samples must be at least 3.")
        if self.screen_half_width_m <= 0.0:
            raise ValueError("screen_half_width_m must be positive.")
        if self.wavelength_m <= 0:
             raise ValueError("wavelength_m must be positive")
        if self.slit_separation_m <= 0:
            raise ValueError("slit_separation_m must be positive")
        if self.screen_distance_m <= 0:
            raise ValueError("screen_distance_m must be positive")
        if self.num_samples < 2:
            raise ValueError("num_samples must be at least 2")

class SimulationService:
    """Orchestrates screen sampling without exposing math internals to the GUI."""

    def __init__(self, config: SimulationConfig | None = None) -> None:
        self.config = config or SimulationConfig()

    def compute_profile(self) -> tuple[list[float], list[float]]:
        """Return (positions_m, intensities) for the configured screen."""
        n = self.config.num_samples
        half_w = self.config.screen_half_width_m
        step = (2.0 * half_w) / (n-1)
        positions = [-half_w + i * step for i in range(n)]
        intensities = sample_screen_intensity(
            positions_m=positions,
            wavelength_m=self.config.wavelength_m,
            slit_separation_m=self.config.slit_separation_m,
            screen_distance_m=self.config.screen_distance_m,
            amplitude=self.config.amplitude,
        )
        return positions, intensities
