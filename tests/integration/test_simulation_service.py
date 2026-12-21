"""Integration tests for SimulationService."""
import math
import pytest

from src.services.simulation_service import SimulationConfig, SimulationService


def test_compute_profile_shape_and_peak() -> None:
    service = SimulationService(SimulationConfig(num_samples=51, amplitude=1.0))
    positions, intensities = service.compute_profile()

    assert len(positions) == 51
    assert len(intensities) == 51
    assert intensities[25] == max(intensities)


def test_default_service_uses_default_config() -> None:
    service = SimulationService()
    positions, intensities = service.compute_profile()

    assert len(positions) == service.config.num_samples
    assert len(intensities) == len(positions)
    assert all(math.isfinite(value) for value in intensities)


def test_invalid_config() -> None:
    with pytest.raises(ValueError):
        SimulationConfig(num_samples=2)

    with pytest.raises(ValueError):
        SimulationConfig(screen_half_width_m=0.0)


@pytest.mark.parametrize(
    "overrides",
    [
        {"wavelength_m": 0.0},
        {"wavelength_m": -500e-9},
        {"slit_separation_m": 0.0},
        {"slit_separation_m": -100e-6},
        {"screen_distance_m": 0.0},
        {"screen_distance_m": -1.0},
        {"amplitude": -1.0},
        {"screen_half_width_m": -0.01},
    ],
)
def test_validation_rejects_invalid_config_values(overrides: dict[str, float]) -> None:
    with pytest.raises((ValueError, TypeError)):
        config = SimulationConfig(**overrides)
        SimulationService(config).compute_profile()


@pytest.mark.parametrize("bad_value", [math.nan, math.inf, -math.inf])
def test_validation_rejects_non_finite_values(bad_value: float) -> None:
    with pytest.raises((ValueError, TypeError)):
        config = SimulationConfig(wavelength_m=bad_value)
        SimulationService(config).compute_profile()
