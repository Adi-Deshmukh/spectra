"""
SPECTRA DC Offset Removal
"""

import numpy as np


def remove_dc_offset(samples: np.ndarray) -> np.ndarray:
    """Remove DC offset by subtracting the mean of real and imaginary components."""
    if samples.size == 0:
        return samples
    mean_val = np.mean(samples)
    return (samples - mean_val).astype(samples.dtype)
