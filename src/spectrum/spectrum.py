"""
SPECTRA Spectral Analysis Engine
Computes FFT Spectrum, Welch PSD, STFT Spectrogram, Constellation Points, and M2M4 SNR.
"""

import numpy as np
from scipy import signal as dsp_signal
from typing import Dict, Any, Optional


def analyze_freq_domain(
    signal: np.ndarray,
    sample_rate: float,
    max_plot_points: int = 1000
) -> Dict[str, Any]:
    n_samples = len(signal)
    if n_samples == 0:
        return {"characteristics": {}, "chart_data": {}}

    fft_vals = np.fft.fftshift(np.fft.fft(signal) / n_samples)
    freqs = np.fft.fftshift(np.fft.fftfreq(n_samples, d=1.0 / sample_rate))
    fft_mag_db = 20 * np.log10(np.abs(fft_vals) + 1e-12)

    nperseg = min(1024, n_samples)
    psd_freqs, psd_vals = dsp_signal.welch(signal, fs=sample_rate, nperseg=nperseg, return_onesided=False)
    psd_freqs = np.fft.fftshift(psd_freqs)
    psd_vals = np.fft.fftshift(psd_vals)
    psd_db = 10 * np.log10(psd_vals + 1e-12)

    peak_idx = np.argmax(psd_vals)
    dominant_freq = float(psd_freqs[peak_idx])

    total_power = np.sum(psd_vals)
    if total_power > 0:
        cum_power = np.cumsum(psd_vals) / total_power
        low_idx = min(int(np.searchsorted(cum_power, 0.005)), len(psd_freqs) - 1)
        high_idx = min(int(np.searchsorted(cum_power, 0.995)), len(psd_freqs) - 1)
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

    pos_psd = np.abs(psd_vals) + 1e-12
    norm_psd = pos_psd / np.sum(pos_psd)
    spectral_centroid = float(np.sum(psd_freqs * norm_psd))
    spectral_bw = float(np.sqrt(np.sum(((psd_freqs - spectral_centroid)**2) * norm_psd)))

    geom_mean = np.exp(np.mean(np.log(pos_psd)))
    arith_mean = np.mean(pos_psd)
    spectral_flatness = float(geom_mean / arith_mean) if arith_mean > 0 else 0.0

    step_fft = max(1, len(freqs) // max_plot_points)
    idx_fft = np.arange(0, len(freqs), step_fft)
    step_psd = max(1, len(psd_freqs) // max_plot_points)
    idx_psd = np.arange(0, len(psd_freqs), step_psd)

    return {
        "characteristics": {
            "dominant_frequency_hz": dominant_freq,
            "occupied_bandwidth_hz": occupied_bw,
            "bandwidth_3db_hz": bw_3db,
            "spectral_centroid_hz": spectral_centroid,
            "spectral_bandwidth_hz": spectral_bw,
            "spectral_flatness": spectral_flatness,
        },
        "chart_data": {
            "fft_freqs": freqs[idx_fft].tolist(),
            "fft_mag_db": fft_mag_db[idx_fft].tolist(),
            "psd_freqs": psd_freqs[idx_psd].tolist(),
            "psd_db": psd_db[idx_psd].tolist()
        }
    }


def compute_spectrogram(
    signal: np.ndarray,
    sample_rate: float,
    nperseg: int = 256,
    max_bins: int = 200
) -> Dict[str, Any]:
    if len(signal) == 0:
        return {"time": [], "freq": [], "z_db": []}

    f, t, Zxx = dsp_signal.stft(signal, fs=sample_rate, nperseg=nperseg, return_onesided=False)
    f = np.fft.fftshift(f)
    Zxx = np.fft.fftshift(Zxx, axes=0)
    mag_db = 20 * np.log10(np.abs(Zxx) + 1e-6)

    freq_step = max(1, len(f) // max_bins)
    time_step = max(1, len(t) // max_bins)

    return {
        "time": t[::time_step].tolist(),
        "freq": f[::freq_step].tolist(),
        "z_db": mag_db[::freq_step, ::time_step].tolist()
    }


def compute_constellation(signal: np.ndarray, max_points: int = 1500) -> Dict[str, Any]:
    if len(signal) == 0:
        return {"raw": {"i": [], "q": []}, "total_points": 0}

    step = max(1, len(signal) // max_points)
    sub = signal[::step]
    max_mag = np.max(np.abs(signal))
    norm_sub = sub / max_mag if max_mag > 0 else sub

    return {
        "raw": {"i": sub.real.tolist(), "q": sub.imag.tolist()},
        "normalized": {"i": norm_sub.real.tolist(), "q": norm_sub.imag.tolist()},
        "total_points": len(sub)
    }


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
