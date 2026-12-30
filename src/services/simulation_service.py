"""Validation and orchestration service for 2D and 3D double-slit simulations."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from src.math_framework.quantum_slit import (
    compute_intensity_profiles,
    sample_particle_hits,
)

VALID_SOURCES = ("photon", "electron")
VALID_DISPLAY_MODES = ("both", "wave", "particles")


def _check_positive_finite(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number.")
    numeric = float(value)
    if not math.isfinite(numeric) or numeric <= 0.0:
        raise ValueError(f"{name} must be positive and finite.")
    return numeric


@dataclass(frozen=True)
class SimulationConfig:
    """Validated parameters for a double-slit simulation."""

    wavelength_m: float = 532e-9
    slit_separation_m: float = 1.0e-4
    slit_width_m: float = 2.0e-5
    screen_distance_m: float = 1.0
    screen_half_width_m: float = 0.02
    num_samples: int = 301
    amplitude: float = 1.0
    source_mode: str = "photon"
    display_mode: str = "both"
    which_path_detector: bool = False
    show_classical_curve: bool = True

    def __post_init__(self) -> None:
        if isinstance(self.num_samples, bool) or not isinstance(self.num_samples, int):
            raise TypeError("num_samples must be an integer.")
        if self.num_samples < 3:
            raise ValueError("num_samples must be at least 3.")
        _check_positive_finite(self.wavelength_m, "wavelength_m")
        _check_positive_finite(self.slit_separation_m, "slit_separation_m")
        _check_positive_finite(self.slit_width_m, "slit_width_m")
        _check_positive_finite(self.screen_distance_m, "screen_distance_m")
        _check_positive_finite(self.screen_half_width_m, "screen_half_width_m")
        _check_positive_finite(self.amplitude, "amplitude")

        if self.source_mode not in VALID_SOURCES:
            raise ValueError(f"source_mode must be one of {VALID_SOURCES}.")
        if self.display_mode not in VALID_DISPLAY_MODES:
            raise ValueError(f"display_mode must be one of {VALID_DISPLAY_MODES}.")
        if not isinstance(self.which_path_detector, bool):
            raise TypeError("which_path_detector must be a bool.")
        if not isinstance(self.show_classical_curve, bool):
            raise TypeError("show_classical_curve must be a bool.")


class SimulationService:
    """Orchestrates quantum profiles and particle sampling for GUI layers."""

    def __init__(self, config: SimulationConfig | None = None) -> None:
        if config is not None and not isinstance(config, SimulationConfig):
            raise TypeError("config must be a SimulationConfig or None.")
        self.config = config if config is not None else SimulationConfig()

    def positions_x(self) -> list[float]:
        n = self.config.num_samples
        half_w = self.config.screen_half_width_m
        step = (2.0 * half_w) / (n - 1)
        return [-half_w + i * step for i in range(n)]

    def compute_profiles(self) -> tuple[list[float], list[float], list[float]]:
        """Return (positions_x, active_intensity, classical_intensity)."""
        xs = self.positions_x()
        active, classical = compute_intensity_profiles(
            positions_m=xs,
            wavelength_m=self.config.wavelength_m,
            slit_separation_m=self.config.slit_separation_m,
            slit_width_m=self.config.slit_width_m,
            screen_distance_m=self.config.screen_distance_m,
            amplitude=self.config.amplitude,
            which_path_detector=self.config.which_path_detector,
        )
        return xs, active, classical

    def fire_particles(
        self,
        count: int,
        existing_hits: list[float] | None = None,
        seed: int | None = None,
    ) -> list[float]:
        """Append `count` new particle hits sampled from the active profile."""
        xs, active, _ = self.compute_profiles()
        rng = random.Random(seed) if seed is not None else random.Random()
        new_hits = sample_particle_hits(count=count, positions_m=xs, weights=active, rng=rng)
        base = list(existing_hits) if existing_hits else []
        base.extend(new_hits)
        return base
    def compute_profile(self) -> tuple[list[float], list[float]]:
        """Backward-compatible wrapper returning (positions_x, active_intensity)."""
        xs, active, _ = self.compute_profiles()
        return xs, active