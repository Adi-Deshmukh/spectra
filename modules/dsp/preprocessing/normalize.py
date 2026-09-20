"""
SPECTRA Signal Normalization
"""

import numpy as np


def normalize_signal(samples: np.ndarray, target_peak: float = 1.0) -> np.ndarray:
    """Normalize signal magnitude to target peak level."""
    if samples.size == 0:
        return samples
    max_mag = np.max(np.abs(samples))
    if max_mag == 0 or not np.isfinite(max_mag):
        return samples
    return (samples * (target_peak / max_mag)).astype(samples.dtype)
