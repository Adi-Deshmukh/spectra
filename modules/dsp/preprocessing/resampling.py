"""
SPECTRA Signal Resampling
"""

import numpy as np
from scipy.signal import resample_poly


def resample_signal(samples: np.ndarray, up: int, down: int) -> np.ndarray:
    """Polyphase resampling for fractional sample rate changes."""
    if samples.size == 0 or up <= 0 or down <= 0:
        return samples
    if np.iscomplexobj(samples):
        real_p = resample_poly(samples.real, up, down)
        imag_p = resample_poly(samples.imag, up, down)
        return (real_p + 1j * imag_p).astype(samples.dtype)
    return resample_poly(samples, up, down).astype(samples.dtype)
