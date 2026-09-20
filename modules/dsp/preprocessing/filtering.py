"""
SPECTRA Signal Filtering
"""

import numpy as np
from scipy.signal import butter, sosfilt


def lowpass_filter(
    samples: np.ndarray,
    sample_rate: float,
    cutoff_frequency: float,
    filter_order: int = 5
) -> np.ndarray:
    """Apply Butterworth low-pass filter to real or complex signal."""
    if samples.size == 0 or cutoff_frequency >= (sample_rate / 2.0) or cutoff_frequency <= 0:
        return samples

    nyquist = sample_rate / 2.0
    normalized_cutoff = min(cutoff_frequency / nyquist, 0.99)

    sos = butter(filter_order, normalized_cutoff, btype="lowpass", output="sos")

    if np.iscomplexobj(samples):
        real_p = sosfilt(sos, samples.real)
        imag_p = sosfilt(sos, samples.imag)
        return (real_p + 1j * imag_p).astype(samples.dtype)
    return sosfilt(sos, samples).astype(samples.dtype)
