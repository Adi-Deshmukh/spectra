"""
SPECTRA Carrier Frequency & Phase Synchronization
Includes Frequency/Phase Offset Correction.
"""

import numpy as np


def correct_frequency_offset(iq: np.ndarray, frequency_offset_hz: float, sampling_frequency_hz: float) -> np.ndarray:
    if len(iq) == 0 or sampling_frequency_hz <= 0:
        return iq
    n = np.arange(len(iq))
    correction = np.exp(-1j * 2 * np.pi * frequency_offset_hz * n / sampling_frequency_hz)
    return (iq * correction).astype(np.complex64)


def correct_phase_offset(iq: np.ndarray, phase_offset_degrees: float) -> np.ndarray:
    if len(iq) == 0:
        return iq
    phase_rad = np.radians(phase_offset_degrees)
    correction = np.exp(-1j * phase_rad)
    return (iq * correction).astype(np.complex64)


def recover_carrier(
    iq: np.ndarray,
    frequency_offset_hz: float,
    phase_offset_degrees: float,
    sampling_frequency_hz: float,
) -> np.ndarray:
    freq_corr = correct_frequency_offset(iq, frequency_offset_hz, sampling_frequency_hz)
    return correct_phase_offset(freq_corr, phase_offset_degrees)
