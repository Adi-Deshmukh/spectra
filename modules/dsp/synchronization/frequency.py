"""
SPECTRA Carrier Frequency Synchronization & Offset Correction
"""

import numpy as np


def correct_frequency_offset(iq: np.ndarray, frequency_offset_hz: float, sampling_frequency_hz: float) -> np.ndarray:
    if len(iq) == 0 or sampling_frequency_hz <= 0:
        return iq
    n = np.arange(len(iq))
    correction = np.exp(-1j * 2 * np.pi * frequency_offset_hz * n / sampling_frequency_hz)
    return (iq * correction).astype(np.complex64)
