"""
SPECTRA FFT Frequency Domain Analysis
"""

import numpy as np
from typing import Dict, Any


def compute_fft(
    signal: np.ndarray,
    sample_rate: float,
    max_plot_points: int = 1000
) -> Dict[str, Any]:
    n_samples = len(signal)
    if n_samples == 0:
        return {"freqs": [], "mag_db": []}

    fft_vals = np.fft.fftshift(np.fft.fft(signal) / n_samples)
    freqs = np.fft.fftshift(np.fft.fftfreq(n_samples, d=1.0 / sample_rate))
    fft_mag_db = 20 * np.log10(np.abs(fft_vals) + 1e-12)

    step_fft = max(1, len(freqs) // max_plot_points)
    idx_fft = np.arange(0, len(freqs), step_fft)

    return {
        "freqs": freqs[idx_fft].tolist(),
        "mag_db": fft_mag_db[idx_fft].tolist()
    }
