"""Tests for 3D-ready SimulationConfig and SimulationService."""

from __future__ import annotations

import pytest

from src.services.simulation_service import SimulationConfig, SimulationService


def test_compute_profiles_and_fire_particles() -> None:
    cfg = SimulationConfig(num_samples=51, which_path_detector=False, show_classical_curve=True)
    svc = SimulationService(cfg)
    xs, active, classical = svc.compute_profiles()

    assert len(xs) == len(active) == len(classical) == 51
    hits = svc.fire_particles(count=30, seed=7)
    assert len(hits) == 30

    hits2 = svc.fire_particles(count=10, existing_hits=hits, seed=8)
    assert len(hits2) == 40


def test_service_and_config_edge_cases() -> None:
    with pytest.raises(TypeError):
        SimulationService("invalid")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        SimulationConfig(num_samples=True)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        SimulationConfig(source_mode="laser")
    with pytest.raises(ValueError):
        SimulationConfig(display_mode=" hologram")
    with pytest.raises(TypeError):
        SimulationConfig(which_path_detector=1)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        SimulationConfig(show_classical_curve=0)  # type: ignore[arg-type]
