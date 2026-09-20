"""
SPECTRA DSP Signal Detection
"""

from modules.dsp.detection.energy import (
    calculate_signal_power,
    calculate_average_power,
    calculate_energy,
    detect_energy,
    detect_by_average_power,
)

__all__ = [
    "calculate_signal_power",
    "calculate_average_power",
    "calculate_energy",
    "detect_energy",
    "detect_by_average_power",
]
