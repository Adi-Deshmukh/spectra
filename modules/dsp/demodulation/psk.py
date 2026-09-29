"""Explicit 8PSK demodulator."""

from __future__ import annotations
import numpy as np


def demodulate_8psk(symbols: np.ndarray) -> np.ndarray:
    x = np.asarray(symbols, dtype=np.complex64)
    if x.size == 0:
        return np.array([], dtype=np.uint8)
    angles = np.mod(np.angle(x), 2.0 * np.pi)
    indices = np.mod(
        np.floor((angles + np.pi / 8.0) / (2.0 * np.pi / 8.0)).astype(np.int64),
        8,
    )
    bits = np.concatenate(
        [np.array([int(b) for b in format(int(v), "03b")], dtype=np.uint8) for v in indices]
    )
    return bits.astype(np.uint8)
