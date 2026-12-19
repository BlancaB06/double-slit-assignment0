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