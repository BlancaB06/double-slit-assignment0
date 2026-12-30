"""Quantum double-slit profiles, which-path decoherence, and Monte Carlo sampling."""

from __future__ import annotations

import math
import random

from .complex_number import ComplexNumber


def _validate_finite_real(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number, got {type(value).__name__}.")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{name} must be finite, got {value}.")
    return numeric


def _validate_positive_finite(value: object, name: str) -> float:
    numeric = _validate_finite_real(value, name)
    if numeric <= 0.0:
        raise ValueError(f"{name} must be positive and finite, got {value}.")
    return numeric


def single_slit_diffraction_factor(
    x_m: float,
    wavelength_m: float,
    slit_width_m: float,
    screen_distance_m: float,
) -> float:
    """Return normalized diffraction envelope sinc^2(beta) for slit width a."""
    x = _validate_finite_real(x_m, "x_m")
    wavelength = _validate_positive_finite(wavelength_m, "wavelength_m")
    width = _validate_positive_finite(slit_width_m, "slit_width_m")
    dist = _validate_positive_finite(screen_distance_m, "screen_distance_m")

    sin_theta = x / math.hypot(dist, x)
    beta = math.pi * width * sin_theta / wavelength
    if abs(beta) < 1e-9:
        return 1.0
    val = math.sin(beta) / beta
    return val * val


def slit_amplitude(
    x_m: float,
    center_x_m: float,
    wavelength_m: float,
    screen_distance_m: float,
    amplitude: float = 1.0,
) -> ComplexNumber:
    """Complex field contribution from one slit centered at center_x_m."""
    x = _validate_finite_real(x_m, "x_m")
    cx = _validate_finite_real(center_x_m, "center_x_m")
    wavelength = _validate_positive_finite(wavelength_m, "wavelength_m")
    dist = _validate_positive_finite(screen_distance_m, "screen_distance_m")
    amp = _validate_positive_finite(amplitude, "amplitude")

    k = 2.0 * math.pi / wavelength
    path_len = math.hypot(dist, x - cx)
    return ComplexNumber.from_polar(amp, k * path_len)


def compute_intensity_profiles(
    positions_m: list[float],
    wavelength_m: float,
    slit_separation_m: float,
    slit_width_m: float,
    screen_distance_m: float,
    amplitude: float = 1.0,
    which_path_detector: bool = False,
) -> tuple[list[float], list[float]]:
    """Return (active_intensity, classical_intensity) for screen positions."""
    if not isinstance(positions_m, list) or not positions_m:
        raise ValueError("positions_m must be a non-empty list.")
    if not isinstance(which_path_detector, bool):
        raise TypeError("which_path_detector must be a bool.")

    wavelength = _validate_positive_finite(wavelength_m, "wavelength_m")
    sep = _validate_positive_finite(slit_separation_m, "slit_separation_m")
    width = _validate_positive_finite(slit_width_m, "slit_width_m")
    dist = _validate_positive_finite(screen_distance_m, "screen_distance_m")
    amp = _validate_positive_finite(amplitude, "amplitude")

    active: list[float] = []
    classical: list[float] = []

    for x in positions_m:
        env = single_slit_diffraction_factor(x, wavelength, width, dist)
        psi1 = slit_amplitude(x, -0.5 * sep, wavelength, dist, amp)
        psi2 = slit_amplitude(x, +0.5 * sep, wavelength, dist, amp)

        i1 = psi1.magnitude_squared() * env
        i2 = psi2.magnitude_squared() * env
        classical_val = i1 + i2

        if which_path_detector:
            active_val = classical_val
        else:
            active_val = (psi1 + psi2).magnitude_squared() * env

        classical.append(classical_val)
        active.append(active_val)

    return active, classical


def sample_particle_hits(
    count: int,
    positions_m: list[float],
    weights: list[float],
    rng: random.Random | None = None,
) -> list[float]:
    """Sample particle x positions using inverse-CDF over weights."""
    if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
        raise ValueError("count must be a positive integer.")
    if len(positions_m) != len(weights) or len(positions_m) < 2:
        raise ValueError("positions_m and weights must have equal length >= 2.")

    generator = rng if rng is not None else random.Random()
    total = sum(max(0.0, w) for w in weights)
    if total <= 0.0:
        raise ValueError("weights sum must be positive.")

    cdf: list[float] = []
    running = 0.0
    for w in weights:
        running += max(0.0, w) / total
        cdf.append(running)
    cdf[-1] = 1.0

    hits: list[float] = []
    for _ in range(count):
        u = generator.random()
        # Binary search on CDF
        lo, hi = 0, len(cdf) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if cdf[mid] < u:
                lo = mid + 1
            else:
                hi = mid
        hits.append(positions_m[lo])
    return hits   