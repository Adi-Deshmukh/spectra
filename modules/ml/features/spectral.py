"""
SPECTRA Spectral Feature Extraction
"""

import numpy as np
from typing import Dict


def extract_spectral_features(signal: np.ndarray, sample_rate: float) -> Dict[str, float]:
    n_samples = len(signal)
    if n_samples == 0 or sample_rate <= 0:
        return {
            "spectral_centroid_hz": 0.0,
            "spectral_bandwidth_hz": 0.0,
            "spectral_flatness": 0.0,
            "spectral_entropy": 0.0
        }

    fft_vals = np.abs(np.fft.fftshift(np.fft.fft(signal) / n_samples))
    freqs = np.fft.fftshift(np.fft.fftfreq(n_samples, d=1.0 / sample_rate))

    norm_spectrum = fft_vals / (np.sum(fft_vals) + 1e-12)
    spectral_centroid = float(np.sum(freqs * norm_spectrum))
    spectral_bw = float(np.sqrt(np.sum(((freqs - spectral_centroid)**2) * norm_spectrum)))

    pos_spec = fft_vals + 1e-12
    spectral_flatness = float(np.exp(np.mean(np.log(pos_spec))) / np.mean(pos_spec))
    spectral_entropy = float(-np.sum(norm_spectrum * np.log2(norm_spectrum + 1e-12)))

    return {
        "spectral_centroid_hz": spectral_centroid,
        "spectral_bandwidth_hz": spectral_bw,
        "spectral_flatness": spectral_flatness,
        "spectral_entropy": spectral_entropy
    }
