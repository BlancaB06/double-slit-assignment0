
"""Unit tests for wave_optics double-slit calculations."""

from __future__ import annotations

import math
import pytest

from src.math_framework.wave_optics import (
    double_slit_amplitude,
    double_slit_intensity,
    sample_screen_intensity,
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