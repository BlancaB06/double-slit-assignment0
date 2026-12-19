"""Double-slit wave interference calculations using ComplexNumber."""

from __future__ import annotations

import math

from .complex_number import ComplexNumber


def _validate_positive_finite(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number, got {type(value).__name__}.")
    numeric = float(value)
    if not math.isfinite(numeric) or numeric <= 0.0:
        raise ValueError(f"{name} must be positive and finite, got {value}.")
    return numeric


def double_slit_amplitude(
    x_m: float,
    wavelength_m: float,
    slit_separation_m: float,
    screen_distance_m: float,
    amplitude: float = 1.0,
) -> ComplexNumber:
    """Compute complex wave amplitude at screen position x_m for two point-like slits."""
    x = float(x_m)
    if isinstance(x_m, bool) or not isinstance(x_m, (int, float))or not math.isfinite(x):
        raise ValueError("x_m must be a finite real number.")
    wavelength = _validate_positive_finite(wavelength_m, "wavelength_m")
    slit_sep = _validate_positive_finite(slit_separation_m, "slit_separation_m")
    screen_dist = _validate_positive_finite(screen_distance_m, "screen_distance_m")
    amp = _validate_positive_finite(amplitude, "amplitude")

    k = 2.0 * math.pi / wavelength
    r1 = math.hypot(screen_dist, x - slit_sep / 2.0)
    r2 = math.hypot(screen_dist, x + slit_sep / 2.0)

    psi1 = ComplexNumber.from_polar(amp, k * r1)
    psi2 = ComplexNumber.from_polar(amp, k * r2)
    return psi1 + psi2

def double_slit_intensity(
    x_m: float,
    wavelength_m: float,
    slit_separation_m: float,
    screen_distance_m: float,
    amplitude: float = 1.0,
) -> float:
    """Compute intensity I = |psi|^2 at screen position x_m."""
    psi = double_slit_amplitude(
        x_m=x_m,
        wavelength_m=wavelength_m,
        slit_separation_m=slit_separation_m,
        screen_distance_m=screen_distance_m,
        amplitude=amplitude,
    )
    return psi.magnitude_squared() 
def sample_screen_intensity(
    positions_m: list[float],
    wavelength_m: float,
    slit_separation_m: float,
    screen_distance_m: float,
    amplitude: float = 1.0,
) -> list[float]:
    """Compute intensity values for a list of screen positions."""
    return [
        double_slit_intensity(
            x_m=x,
            wavelength_m=wavelength_m,
            slit_separation_m=slit_separation_m,
            screen_distance_m=screen_distance_m,
            amplitude=amplitude,
        )
        for x in positions_m
    ]