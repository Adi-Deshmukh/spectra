"""Frequency discriminator for symbol-sampled 2FSK/4FSK signals."""

from __future__ import annotations
import numpy as np


def demodulate_fsk(symbols: np.ndarray, order: int = 2) -> np.ndarray:
    """Demodulate frequency-symbol samples into bits.

    Assumes each input sample represents one symbol interval. It estimates
    tone levels from observed phase increments; callers should not use this
    for oversampled IQ without timing recovery first.
    """
    x = np.asarray(symbols, dtype=np.complex64)
    if order not in (2, 4):
        raise ValueError("FSK order must be 2 or 4")
    if len(x) < 2:
        return np.array([], dtype=np.uint8)

    increments = np.angle(x[1:] * np.conj(x[:-1]))
    if order == 2:
        threshold = float(np.median(increments))
        return (increments >= threshold).astype(np.uint8)

    # Ordered tone levels, then natural binary labels per detected tone.
    centers = np.quantile(increments, [0.125, 0.375, 0.625, 0.875])
    tone = np.argmin(np.abs(increments[:, None] - centers[None, :]), axis=1)
    return np.asarray(
        [int(bit) for index in tone for bit in format(int(index), "02b")],
        dtype=np.uint8,
    )
