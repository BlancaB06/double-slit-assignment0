from __future__ import annotations

import math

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


def double_slit_amplitude(
    x_m: float,
    wavelength_m: float,
    slit_separation_m: float,
    screen_distance_m: float,
    amplitude: float = 1.0,
) -> ComplexNumber:
    x = _validate_finite_real(x_m, "x_m")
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
    if not isinstance(positions_m, list):
        raise TypeError("positions_m must be a list of floats.")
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


def build_intensity_grid(
    positions_x_m: list[float],
    distances_z_m: list[float],
    wavelength_m: float,
    slit_separation_m: float,
    amplitude: float = 1.0,
) -> list[list[float]]:
    """Compute intensity matrix I[z_idx][x_idx] for 3D surface rendering."""
    if not isinstance(positions_x_m, list) or not isinstance(distances_z_m, list):
        raise TypeError("positions_x_m and distances_z_m must be lists.")
    return [
        [
            double_slit_intensity(
                x_m=x,
                wavelength_m=wavelength_m,
                slit_separation_m=slit_separation_m,
                screen_distance_m=z,
                amplitude=amplitude,
            )
            for x in positions_x_m
        ]
        for z in distances_z_m
    ]