"""Explicit 64QAM demodulator."""

from __future__ import annotations
import numpy as np

_GRAY = {
    -7: (0, 0, 0), -5: (0, 0, 1), -3: (0, 1, 1), -1: (0, 1, 0),
     1: (1, 1, 0),  3: (1, 1, 1),  5: (1, 0, 1),  7: (1, 0, 0),
}
_LEVELS = np.array([-7, -5, -3, -1, 1, 3, 5, 7], dtype=np.float64) / np.sqrt(42.0)


def demodulate_64qam(symbols: np.ndarray) -> np.ndarray:
    x = np.asarray(symbols, dtype=np.complex64)
    if x.size == 0:
        return np.array([], dtype=np.uint8)
    rms = float(np.sqrt(np.mean(np.abs(x) ** 2)))
    if rms > 1e-12:
        x = x / rms
    levels = _LEVELS
    raw_levels = [-7, -5, -3, -1, 1, 3, 5, 7]
    bits: list[int] = []
    for s in x:
        i = raw_levels[int(np.argmin(np.abs(s.real - levels)))]
        q = raw_levels[int(np.argmin(np.abs(s.imag - levels)))]
        bits.extend(_GRAY[i])
        bits.extend(_GRAY[q])
    return np.asarray(bits, dtype=np.uint8)
