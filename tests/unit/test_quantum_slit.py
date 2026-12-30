"""Unit tests for quantum_slit diffraction, which-path detector, and sampling."""

from __future__ import annotations

import math
import random
import pytest

from src.math_framework.quantum_slit import (
    compute_intensity_profiles,
    sample_particle_hits,
    single_slit_diffraction_factor,
    slit_amplitude,
)


def test_single_slit_diffraction_center_and_off_axis() -> None:
    center = single_slit_diffraction_factor(0.0, 532e-9, 20e-6, 1.0)
    assert center == pytest.approx(1.0)

    off = single_slit_diffraction_factor(0.01, 532e-9, 20e-6, 1.0)
    assert 0.0 <= off < 1.0


def test_slit_amplitude_and_profiles_interference_vs_detector() -> None:
    xs = [-0.01, -0.005, 0.0, 0.005, 0.01]
    amp = slit_amplitude(0.0, -50e-6, 532e-9, 1.0, amplitude=1.0)
    assert amp.magnitude() == pytest.approx(1.0)

    coherent, classical = compute_intensity_profiles(
        positions_m=xs,
        wavelength_m=532e-9,
        slit_separation_m=100e-6,
        slit_width_m=20e-6,
        screen_distance_m=1.0,
        amplitude=1.0,
        which_path_detector=False,
    )
    decoherent, classical2 = compute_intensity_profiles(
        positions_m=xs,
        wavelength_m=532e-9,
        slit_separation_m=100e-6,
        slit_width_m=20e-6,
        screen_distance_m=1.0,
        amplitude=1.0,
        which_path_detector=True,
    )

    assert len(coherent) == len(xs)
    assert classical == classical2
    assert decoherent == pytest.approx(classical)
    assert max(coherent) > max(decoherent)


def test_sample_particle_hits_deterministic_and_errors() -> None:
    xs = [-0.01, -0.005, 0.0, 0.005, 0.01]
    weights = [0.1, 0.2, 1.0, 0.2, 0.1]
    rng = random.Random(123)

    hits = sample_particle_hits(count=20, positions_m=xs, weights=weights, rng=rng)
    assert len(hits) == 20
    assert all(h in xs for h in hits)

    # Default rng branch
    hits_default = sample_particle_hits(count=3, positions_m=xs, weights=weights)
    assert len(hits_default) == 3

    with pytest.raises(ValueError):
        sample_particle_hits(0, xs, weights)
    with pytest.raises(ValueError):
        sample_particle_hits(5, xs, [1.0, 2.0])
    with pytest.raises(ValueError):
        sample_particle_hits(5, xs, [0.0] * len(xs))


def test_quantum_slit_validation_errors() -> None:
    with pytest.raises(TypeError):
        single_slit_diffraction_factor(True, 532e-9, 20e-6, 1.0)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        single_slit_diffraction_factor(math.nan, 532e-9, 20e-6, 1.0)
    with pytest.raises(ValueError):
        single_slit_diffraction_factor(0.0, 0.0, 20e-6, 1.0)
    with pytest.raises(ValueError):
        compute_intensity_profiles([], 532e-9, 100e-6, 20e-6, 1.0)
    with pytest.raises(TypeError):
        compute_intensity_profiles(
            [0.0],
            532e-9,
            100e-6,
            20e-6,
            1.0,
            which_path_detector="no",  # type: ignore[arg-type]
        )
