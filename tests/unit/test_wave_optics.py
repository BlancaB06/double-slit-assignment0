
"""Unit tests for wave_optics double-slit calculations."""

from __future__ import annotations

import math
import pytest

from src.math_framework.wave_optics import (
    double_slit_amplitude,
    double_slit_intensity,
    sample_screen_intensity, 
    build_intensity_grid
)


def test_center_constructive_interference() -> None:
    wavelength = 500e-9
    slit_sep = 1e-4
    screen_dist = 1.0

    psi_center = double_slit_amplitude(0.0, wavelength, slit_sep, screen_dist, amplitude=1.0)
    intensity_center = double_slit_intensity(0.0, wavelength, slit_sep, screen_dist, amplitude=1.0)

    assert math.isclose(psi_center.magnitude(), 2.0, rel_tol=1e-12)
    assert math.isclose(intensity_center, 4.0, rel_tol=1e-12)


def test_symmetry_and_sampling() -> None:
    xs = [-0.01, -0.005, 0.0, 0.005, 0.01]
    intensities = sample_screen_intensity(xs, 532e-9, 2e-4, 1.5, amplitude=1.0)

    assert len(intensities) == len(xs)
    assert math.isclose(intensities[0], intensities[-1], rel_tol=1e-12)
    assert math.isclose(intensities[1], intensities[-2], rel_tol=1e-12)

def test_validation_errors() -> None:
    with pytest.raises(ValueError):
        double_slit_amplitude(math.nan, 500e-9, 1e-4, 1.0)

    with pytest.raises(ValueError):
        double_slit_amplitude(0.0, 0.0, 1e-4, 1.0)

    with pytest.raises(TypeError):
        double_slit_amplitude(0.0, True, 1e-4, 1.0)

def test_validation_edges_and_sampling_errors() -> None:
    with pytest.raises((ValueError, TypeError)):
        double_slit_amplitude(math.inf, 500e-9, 1e-4, 1.0, amplitude=1.0)

    for screen_dist in (0.0, -1.0):
        with pytest.raises((ValueError, TypeError)):
            double_slit_amplitude(0.0, 500e-9, 1e-4, screen_dist, amplitude=1.0)
        with pytest.raises((ValueError, TypeError)):
            double_slit_intensity(0.0, 500e-9, 1e-4, screen_dist, amplitude=1.0)

    sampled = sample_screen_intensity([], 532e-9, 2e-4, 1.5, amplitude=1.0)
    assert sampled == []
    for bad_amp in (-1.0, math.nan, math.inf):
        with pytest.raises((ValueError, TypeError)):
            double_slit_amplitude(0.0, 500e-9, 1e-4, 1.0, amplitude=bad_amp)
        with pytest.raises((ValueError, TypeError)):
            double_slit_intensity(0.0, 500e-9, 1e-4, 1.0, amplitude=bad_amp)

    for bad_pos in ([math.nan], [math.inf]):
        with pytest.raises((ValueError, TypeError)):
            sample_screen_intensity(bad_pos, 532e-9, 2e-4, 1.5, amplitude=1.0)

def test_build_intensity_grid_and_validation() -> None:
    grid = build_intensity_grid(
        positions_x_m=[-0.005, 0.0, 0.005],
        distances_z_m=[0.5, 1.0],
        wavelength_m=532e-9,
        slit_separation_m=100e-6,
        amplitude=1.0,
    )
    assert len(grid) == 2
    assert len(grid[0]) == 3
    assert all(val >= 0.0 for row in grid for val in row)

    with pytest.raises(TypeError):
        build_intensity_grid("bad", [1.0], 532e-9, 100e-6)  # type: ignore[arg-type]

    with pytest.raises(TypeError):
        build_intensity_grid([0.0], "bad", 532e-9, 100e-6)  # type: ignore[arg-type]