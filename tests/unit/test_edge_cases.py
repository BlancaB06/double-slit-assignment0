"""Edge-case unit tests for math_framework and services."""

from __future__ import annotations

import pytest

from src.math_framework.complex_number import ComplexNumber
import src.math_framework.wave_optics as wave_optics
from src.services.simulation_service import SimulationConfig, SimulationService


def test_complex_number_operations_and_reverse_ops() -> None:
    z = ComplexNumber(3.0, 4.0)
    assert z.magnitude() == pytest.approx(5.0)
    assert z.conjugate() == ComplexNumber(3.0, -4.0)
    assert z.phase() != 0.0

    # Operații directe și inverse (scalar + ComplexNumber)
    assert (2.0 + z) == ComplexNumber(5.0, 4.0)
    assert (z + 2.0) == ComplexNumber(5.0, 4.0)
    assert (10.0 - z) == ComplexNumber(7.0, -4.0)
    assert (2.0 * z) == ComplexNumber(6.0, 8.0)
    assert (z / 2.0) == ComplexNumber(1.5, 2.0)

    # Împărțire la zero
    with pytest.raises((ZeroDivisionError, ValueError)):
        _ = z / ComplexNumber(0.0, 0.0)


def test_complex_from_polar_zero_radius() -> None:
    z = ComplexNumber.from_polar(0.0, 1.23)
    assert z.real == pytest.approx(0.0)
    assert z.imag == pytest.approx(0.0)


def test_wave_optics_exp_nonzero_and_validations() -> None:
    if hasattr(wave_optics, "complex_exp"):
        val_zero = wave_optics.complex_exp(ComplexNumber(0.0, 0.0))
        val_imag = wave_optics.complex_exp(ComplexNumber(0.0, 3.141592653589793))
        assert val_zero.real == pytest.approx(1.0)
        assert val_imag.real == pytest.approx(-1.0, abs=1e-6)

    # Validări pe parametri fizici invalizi (dacă există funcții dedicate)
    if hasattr(wave_optics, "intensity_profile"):
        with pytest.raises(ValueError):
            wave_optics.intensity_profile(
                wavelength_m=-500e-9,
                slit_separation_m=250e-6,
                screen_distance_m=1.0,
                positions=[-0.01, 0.0, 0.01],
            )


def test_simulation_service_default_constructor_and_config_validation() -> None:
    service = SimulationService(SimulationConfig())
    positions, intensities = service.compute_profile()
    assert len(positions) == len(intensities)
    assert len(positions) > 0
    assert all(intensity >= 0.0 for intensity in intensities)

    with pytest.raises(ValueError):
        SimulationConfig(
            wavelength_m=0.0,
            slit_separation_m=250e-6,
            screen_distance_m=1.0,
            num_samples=100,
        )

    with pytest.raises(ValueError):
        SimulationConfig(
            wavelength_m=532e-9,
            slit_separation_m=250e-6,
            screen_distance_m=1.0,
            num_samples=1,
        )
def test_layer_import_boundaries() -> None:
    """Verifică strict arhitectura pe 3 straturi (fără dependențe inverse)."""
    from pathlib import Path

    math_dir = Path("src/math_framework")
    if math_dir.exists():
        for py_file in math_dir.rglob("*.py"):
            content = py_file.read_text(encoding="utf-8")
            assert "services" not in content
            assert "gui" not in content

    services_dir = Path("src/services")
    if services_dir.exists():
        for py_file in services_dir.rglob("*.py"):
            content = py_file.read_text(encoding="utf-8")
            assert "gui" not in content

def test_simulation_config_bool_and_type_guards() -> None:
    import math

    for bad in (True, False, "532e-9", math.nan, math.inf, -math.inf, -1.0):
        with pytest.raises((TypeError, ValueError)):
            SimulationConfig(wavelength_m=bad)  # type: ignore[arg-type]