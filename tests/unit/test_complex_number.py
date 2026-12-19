"""Unit tests for ComplexNumber."""

from __future__ import annotations

import math
import pytest

from src.math_framework.complex_number import ComplexNumber


def test_construction_and_validation() -> None:
    z = ComplexNumber(3, -4)
    assert z.real == 3.0
    assert z.imag == -4.0

    with pytest.raises(TypeError):
        ComplexNumber(True, 0)  # type: ignore[arg-type]

    with pytest.raises(ValueError):
        ComplexNumber(math.nan, 0)

    with pytest.raises(ValueError):
        ComplexNumber(0, math.inf)


def test_polar_and_properties() -> None:
    z = ComplexNumber.from_polar(2.0, math.pi / 2)
    assert math.isclose(z.real, 0.0, abs_tol=1e-12)
    assert math.isclose(z.imag, 2.0, abs_tol=1e-12)
    assert math.isclose(z.magnitude(), 2.0, rel_tol=1e-12)
    assert math.isclose(z.magnitude_squared(), 4.0, rel_tol=1e-12)
    assert math.isclose(z.phase(), math.pi / 2, rel_tol=1e-12)

    conj = ComplexNumber(3.0, 4.0).conjugate()
    assert conj == ComplexNumber(3.0, -4.0)

    with pytest.raises(ValueError):
        ComplexNumber.from_polar(-1.0, 0.0)
def test_arithmetic_and_reverse_ops() -> None:
    a = ComplexNumber(1.0, 2.0)
    b = ComplexNumber(3.0, -4.0)

    assert a + b == ComplexNumber(4.0, -2.0)
    assert 2 + a == ComplexNumber(3.0, 2.0)
    assert a - b == ComplexNumber(-2.0, 6.0)
    assert 5 - a == ComplexNumber(4.0, -2.0)
    assert -a == ComplexNumber(-1.0, -2.0)

    prod = a * b
    assert prod == ComplexNumber(11.0, 2.0)
    assert 2 * a == ComplexNumber(2.0, 4.0)

    quot = ComplexNumber(11.0, 2.0) / b
    assert math.isclose(quot.real, 1.0, rel_tol=1e-12)
    assert math.isclose(quot.imag, 2.0, rel_tol=1e-12)

    inv = 1 / ComplexNumber(0.0, 1.0)
    assert math.isclose(inv.real, 0.0, abs_tol=1e-12)
    assert math.isclose(inv.imag, -1.0, abs_tol=1e-12)

    with pytest.raises(ZeroDivisionError):
        _ = a / ComplexNumber(0.0, 0.0)


def test_exp() -> None:
    euler = ComplexNumber(0.0, math.pi).exp()
    assert math.isclose(euler.real, -1.0, abs_tol=1e-12)
    assert math.isclose(euler.imag, 0.0, abs_tol=1e-12)