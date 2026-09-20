"""
SPECTRA BFSK Demodulator
"""

import numpy as np


def demodulate_fsk(symbols: np.ndarray) -> np.ndarray:
    """BFSK demodulator based on phase derivative / inst frequency sign."""
    symbols = np.asarray(symbols)
    if len(symbols) <= 1:
        return np.zeros(len(symbols), dtype=np.uint8)
    phase = np.angle(symbols)
    d_phase = np.diff(np.unwrap(phase))
    bits = np.where(d_phase >= 0, 0, 1).astype(np.uint8)
    return np.pad(bits, (0, 1), mode="edge")
