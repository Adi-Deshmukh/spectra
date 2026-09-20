"""
SPECTRA QPSK Demodulator
"""

import numpy as np


def demodulate_qpsk(symbols: np.ndarray) -> np.ndarray:
    """QPSK Gray demodulator: (+I, +Q) -> 00, (-I, +Q) -> 10, (-I, -Q) -> 11, (+I, -Q) -> 01"""
    symbols = np.asarray(symbols)
    if len(symbols) == 0:
        return np.array([], dtype=np.uint8)
    bits = []
    for s in symbols:
        if s.real >= 0 and s.imag >= 0:
            bits.extend([0, 0])
        elif s.real < 0 and s.imag >= 0:
            bits.extend([1, 0])
        elif s.real < 0 and s.imag < 0:
            bits.extend([1, 1])
        else:
            bits.extend([0, 1])
    return np.array(bits, dtype=np.uint8)
