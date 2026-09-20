"""
SPECTRA Symbol Timing Recovery
Estimates symbol sampling offset and samples symbol-spaced IQ points.
"""

from typing import Optional
import numpy as np


def estimate_timing_offset(iq: np.ndarray, samples_per_symbol: int) -> int:
    if samples_per_symbol <= 0 or len(iq) == 0:
        return 0

    best_offset = 0
    best_metric = -np.inf

    for offset in range(samples_per_symbol):
        samples = iq[offset::samples_per_symbol]
        if len(samples) == 0:
            continue
        metric = float(np.mean(np.abs(samples) ** 2))
        if metric > best_metric:
            best_metric = metric
            best_offset = offset

    return best_offset


def sample_symbols(iq: np.ndarray, samples_per_symbol: int, timing_offset: Optional[int] = None) -> np.ndarray:
    if samples_per_symbol <= 0 or len(iq) == 0:
        return iq

    if timing_offset is None:
        timing_offset = estimate_timing_offset(iq, samples_per_symbol)

    timing_offset = max(0, min(timing_offset, samples_per_symbol - 1))
    return iq[timing_offset::samples_per_symbol]
