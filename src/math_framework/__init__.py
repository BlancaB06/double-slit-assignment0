"""Custom mathematical framework built from scratch."""

from .complex_number import ComplexNumber
from .wave_optics import (
    double_slit_amplitude,
    double_slit_intensity,
    sample_screen_intensity,

)

__all__ = [
    "ComplexNumber",
    "double_slit_amplitude",
    "double_slit_intensity",
    "sample_screen_intensity",
    "build_intensity_grid"
]