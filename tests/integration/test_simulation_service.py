"""Integration tests for SimulationService."""

from __future__ import annotations

import pytest

from src.services.simulation_service import SimulationConfig, SimulationService


def test_compute_profile_shape_and_peak() -> None:
    service = SimulationService(SimulationConfig(num_samples=51, amplitude=1.0))
    positions, intensities = service.compute_profile()

    assert len(positions) == 51
    assert len(intensities) == 51
    assert intensities[25] == max(intensities)


def test_invalid_config() -> None:
    with pytest.raises(ValueError):
        SimulationConfig(num_samples=2)

    with pytest.raises(ValueError):
        SimulationConfig(screen_half_width_m=0.0)