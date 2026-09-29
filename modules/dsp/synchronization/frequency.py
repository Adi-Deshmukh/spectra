"""Frequency offset estimation and correction for complex baseband IQ."""

from __future__ import annotations

import numpy as np


def estimate_frequency_offset(
    iq: np.ndarray,
    sampling_frequency_hz: float,
    modulation_hint: str | None = None,
) -> dict:
    """Estimate a coarse frequency offset from the dominant spectral component.

    A raw IQ file can be centered anywhere relative to the receiver LO, so this
    is a *coarse baseband offset* estimate. It is not an absolute RF-frequency
    measurement.
    """
    x = np.asarray(iq, dtype=np.complex64)
    fs = float(sampling_frequency_hz)
    if x.size < 32 or fs <= 0:
        return {"offset_hz": 0.0, "confidence": 0.0, "method": "Insufficient samples"}

    x = x - np.mean(x)
    window = np.hanning(x.size)
    nfft = 1 << int(np.ceil(np.log2(min(max(x.size, 256), 65536))))
    nfft = max(256, min(nfft, 65536))
    spectrum = np.fft.fftshift(np.fft.fft(x * window, n=nfft))
    freqs = np.fft.fftshift(np.fft.fftfreq(nfft, d=1.0 / fs))
    power = np.abs(spectrum) ** 2
    peak_idx = int(np.argmax(power))
    floor = float(np.median(power)) + 1e-12
    peak_to_floor = float(power[peak_idx] / floor)
    confidence = float(np.clip(np.log10(max(peak_to_floor, 1.0)) / 3.0, 0.0, 0.95))

    return {
        "offset_hz": float(freqs[peak_idx]),
        "confidence": round(confidence, 3),
        "method": "Windowed FFT peak (coarse baseband offset)",
        "peak_to_floor_ratio": round(peak_to_floor, 2),
    }


def correct_frequency_offset(
    iq: np.ndarray,
    frequency_offset_hz: float,
    sampling_frequency_hz: float,
) -> np.ndarray:
    if len(iq) == 0 or sampling_frequency_hz <= 0:
        return np.asarray(iq)
    n = np.arange(len(iq), dtype=np.float64)
    correction = np.exp(
        -1j * 2.0 * np.pi * float(frequency_offset_hz) * n / float(sampling_frequency_hz)
    )
    return (np.asarray(iq) * correction).astype(np.complex64)
