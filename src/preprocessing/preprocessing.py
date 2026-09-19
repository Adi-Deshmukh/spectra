"""
SPECTRA Signal Preprocessing Utilities
"""

import numpy as np
from scipy.signal import butter, sosfilt, resample_poly


def remove_dc_offset(samples: np.ndarray) -> np.ndarray:
    """Remove DC offset by subtracting the mean of real and imaginary components."""
    if samples.size == 0:
        return samples
    mean_val = np.mean(samples)
    return (samples - mean_val).astype(samples.dtype)


def normalize_signal(samples: np.ndarray, target_peak: float = 1.0) -> np.ndarray:
    """Normalize signal magnitude to target peak level."""
    if samples.size == 0:
        return samples
    max_mag = np.max(np.abs(samples))
    if max_mag == 0 or not np.isfinite(max_mag):
        return samples
    return (samples * (target_peak / max_mag)).astype(samples.dtype)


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


def resample_signal(samples: np.ndarray, up: int, down: int) -> np.ndarray:
    """Polyphase resampling for fractional sample rate changes."""
    if samples.size == 0 or up <= 0 or down <= 0:
        return samples
    if np.iscomplexobj(samples):
        real_p = resample_poly(samples.real, up, down)
        imag_p = resample_poly(samples.imag, up, down)
        return (real_p + 1j * imag_p).astype(samples.dtype)
    return resample_poly(samples, up, down).astype(samples.dtype)
