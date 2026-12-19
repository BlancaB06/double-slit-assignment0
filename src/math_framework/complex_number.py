"""Custom complex number implementation built from scratch."""

from __future__ import annotations

import math
from dataclasses import dataclass


def _validate_finite_real(value: object, name: str) -> float:
    """Validate that value is a finite real number (excluding booleans)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number, got {type(value).__name__}.")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{name} must be finite, got {value}.")
    return numeric
@dataclass(frozen=True)
class ComplexNumber:
    """Immutable complex number z = real + imag * i."""

    real: float = 0.0
    imag: float = 0.0

    def __post_init__(self) -> None:
        real_val = _validate_finite_real(self.real, "real")
        imag_val = _validate_finite_real(self.imag, "imag")
        object.__setattr__(self, "real", real_val)
        object.__setattr__(self, "imag", imag_val)

    @classmethod
    def from_polar(cls, magnitude: float, phase_rad: float) -> ComplexNumber:
        """Construct a complex number from polar coordinates (r, theta)."""
        r = _validate_finite_real(magnitude, "magnitude")
        theta = _validate_finite_real(phase_rad, "phase_rad")
        if r < 0.0:
            raise ValueError("magnitude must be non-negative.")
        return cls(r * math.cos(theta), r * math.sin(theta))

    def _coerce(self, other: object) -> ComplexNumber:
        if isinstance(other, ComplexNumber):
            return other
        return ComplexNumber(_validate_finite_real(other, "other"), 0.0)

    def conjugate(self) -> ComplexNumber:
        """Return the complex conjugate."""
        return ComplexNumber(self.real, -self.imag)

    def magnitude_squared(self) -> float:
        """Return |z|^2."""
        return self.real * self.real + self.imag * self.imag

    def magnitude(self) -> float:
        """Return |z|."""
        return math.hypot(self.real, self.imag)

    def phase(self) -> float:
        """Return arg(z) in (-pi, pi]."""
        return math.atan2(self.imag, self.real)

    def exp(self) -> ComplexNumber:
        """Return exp(z) = exp(real) * (cos(imag) + i * sin(imag))."""
        scale = math.exp(self.real)
        return ComplexNumber(scale * math.cos(self.imag), scale * math.sin(self.imag))

    def __add__(self, other: object) -> ComplexNumber:
        rhs = self.__coerce(other)
        return ComplexNumber(self.real + rhs.real, self.imag + rhs.imag)

    def __radd__(self, other: object) -> ComplexNumber:
        return self.__add__(other)

    def __sub__(self, other: object) -> ComplexNumber:
        rhs = self.__coerce(other)
        return ComplexNumber(self.real - rhs.real, self.imag - rhs.imag)

    def __rsub__(self, other: object) -> ComplexNumber:
        lhs = ComplexNumber(_validate_finite_real(other, "other"), 0.0)
        return lhs.__sub__(self)

    def __mul__(self, other: object) -> ComplexNumber:
        rhs = self.__coerce(other)
        return ComplexNumber(
            self.real * rhs.real - self.imag * rhs.imag,
            self.real * rhs.imag + self.imag * rhs.real,
        )

    def __rmul__(self, other: object) -> ComplexNumber:
        return self.__mul__(other)

    def __truediv__(self, other: object) -> ComplexNumber:
        rhs = self._coerce(other)
        denom = rhs.magnitude_squared()
        if denom == 0.0:
            raise ZeroDivisionError("Cannot divide by zero complex number.")
        num = self * rhs.conjugate()
        return ComplexNumber(num.real / denom, num.imag / denom)

    def __rtruediv__(self, other: object) -> ComplexNumber:
        lhs = ComplexNumber(_validate_finite_real(other, "other"), 0.0)
        return lhs.__truediv__(self)

    def __neg__(self) -> ComplexNumber:
        return ComplexNumber(-self.real, -self.imag)