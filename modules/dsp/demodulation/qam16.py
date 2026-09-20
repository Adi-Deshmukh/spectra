"""
SPECTRA 16-QAM Demodulator
"""

import numpy as np


def demodulate_16qam(symbols: np.ndarray) -> np.ndarray:
    """16QAM Gray demodulator."""
    symbols = np.asarray(symbols, dtype=np.complex128)
    if len(symbols) == 0:
        return np.array([], dtype=np.uint8)

    rms = np.sqrt(np.mean(np.abs(symbols) ** 2))
    norm_sig = symbols / rms if rms > 1e-12 else symbols

    levels = np.array([-3 / np.sqrt(10), -1 / np.sqrt(10), 1 / np.sqrt(10), 3 / np.sqrt(10)])
    gray_bits = {0: (0, 0), 1: (0, 1), 2: (1, 1), 3: (1, 0)}

    bits = []
    for s in norm_sig:
        i_idx = int(np.argmin(np.abs(s.real - levels)))
        q_idx = int(np.argmin(np.abs(s.imag - levels)))
        bits.extend(gray_bits[i_idx])
        bits.extend(gray_bits[q_idx])

    return np.array(bits, dtype=np.uint8)
