"""
SPECTRA Signal-to-Noise Ratio (SNR) Estimation
M2M4 Moments & Spectral Noise Floor
"""

import numpy as np
from typing import Dict, Any


def estimate_snr(signal: np.ndarray) -> Dict[str, Any]:
    if len(signal) == 0:
        return {"snr_db": 0.0, "confidence": "Low", "method": "DSP"}

    mag_sq = np.abs(signal)**2
    m2 = np.mean(mag_sq)
    m4 = np.mean(mag_sq**2)
    denom = 2 * (m2**2) - m4
    if denom > 0:
        s_est = np.sqrt(denom)
        n_est = m2 - s_est
        snr_m2m4 = float(10 * np.log10(s_est / n_est)) if n_est > 0 else 30.0
    else:
        snr_m2m4 = 0.0

    psd_vals = np.abs(np.fft.fft(signal))**2
    noise_power_est = np.median(np.sort(psd_vals)[: max(1, len(psd_vals) // 4)])
    signal_power_est = max(1e-12, np.mean(psd_vals) - noise_power_est)
    snr_spectral = float(10 * np.log10(signal_power_est / (noise_power_est + 1e-12)))

    snr_db = float(np.clip(0.6 * snr_m2m4 + 0.4 * snr_spectral, -5.0, 45.0))
    confidence = "High" if snr_db > 10 else ("Medium" if snr_db > 3 else "Low")

    return {
        "snr_db": round(snr_db, 2),
        "confidence": confidence,
        "method": "DSP (M2M4 Moments + Spectral Noise Floor)"
    }
