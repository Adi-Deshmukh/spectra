"""
SPECTRA BPSK Demodulator
"""

import numpy as np


def demodulate_bpsk(symbols: np.ndarray) -> np.ndarray:
    """BPSK demodulator: Real >= 0 -> 0, Real < 0 -> 1"""
    symbols = np.asarray(symbols)
    if len(symbols) == 0:
        return np.array([], dtype=np.uint8)
    return np.where(symbols.real >= 0, 0, 1).astype(np.uint8)
