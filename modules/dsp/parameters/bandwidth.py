"""
SPECTRA Bandwidth Estimation
"""

import numpy as np
from scipy import signal as dsp_signal
from typing import Dict, Any


def estimate_bandwidth(
    signal: np.ndarray,
    sample_rate: float,
    power_threshold_percent: float = 0.99
) -> Dict[str, float]:
    """Estimate occupied bandwidth and 3dB bandwidth from signal."""
    n_samples = len(signal)
    if n_samples == 0 or sample_rate <= 0:
        return {"occupied_bandwidth_hz": 0.0, "bandwidth_3db_hz": 0.0}

    nperseg = min(1024, n_samples)
    psd_freqs, psd_vals = dsp_signal.welch(signal, fs=sample_rate, nperseg=nperseg, return_onesided=False)
    psd_freqs = np.fft.fftshift(psd_freqs)
    psd_vals = np.fft.fftshift(psd_vals)

    total_power = np.sum(psd_vals)
    if total_power > 0:
        cum_power = np.cumsum(psd_vals) / total_power
        tail = (1.0 - power_threshold_percent) / 2.0
        low_idx = min(int(np.searchsorted(cum_power, tail)), len(psd_freqs) - 1)
        high_idx = min(int(np.searchsorted(cum_power, 1.0 - tail)), len(psd_freqs) - 1)
        occupied_bw = float(abs(psd_freqs[high_idx] - psd_freqs[low_idx]))
    else:
        occupied_bw = 0.0

    max_psd = np.max(psd_vals)
    half_power_mask = psd_vals >= (max_psd * 0.5)
    if np.any(half_power_mask):
        half_power_freqs = psd_freqs[half_power_mask]
        bw_3db = float(np.max(half_power_freqs) - np.min(half_power_freqs))
    else:
        bw_3db = 0.0

    return {
        "occupied_bandwidth_hz": occupied_bw,
        "bandwidth_3db_hz": bw_3db
    }
