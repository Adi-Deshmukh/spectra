"""Carrier phase estimation/correction helpers."""

from __future__ import annotations

import numpy as np
from modules.dsp.synchronization.frequency import correct_frequency_offset


def estimate_phase_offset(iq: np.ndarray, modulation_hint: str | None = None) -> dict:
    """Estimate a coarse constant phase rotation for PSK/QAM."""
    x = np.asarray(iq, dtype=np.complex64)
    if x.size < 8:
        return {"offset_degrees": 0.0, "confidence": 0.0, "method": "Insufficient symbols"}

    mod = (modulation_hint or "").upper()
    if "BPSK" in mod:
        order = 2
    elif "QPSK" in mod:
        order = 4
    elif "8PSK" in mod:
        order = 8
    elif "QAM" in mod:
        order = 4
    else:
        return {
            "offset_degrees": 0.0,
            "confidence": 0.0,
            "method": "Phase model unavailable",
        }

    z = x ** order
    mean_phase = np.angle(np.mean(z))
    angle = mean_phase / order
    angle = (angle + np.pi / order) % (2.0 * np.pi / order) - np.pi / order
    coherence = float(np.abs(np.mean(np.exp(1j * order * np.angle(x)))))
    confidence = float(np.clip(coherence, 0.0, 0.95))

    return {
        "offset_degrees": float(np.degrees(angle)),
        "confidence": round(confidence, 3),
        "method": f"m-th-power phase estimator (M={order})",
    }


def correct_phase_offset(iq: np.ndarray, phase_offset_degrees: float) -> np.ndarray:
    if len(iq) == 0:
        return np.asarray(iq)
    phase_rad = np.radians(float(phase_offset_degrees))
    return (np.asarray(iq) * np.exp(-1j * phase_rad)).astype(np.complex64)


def recover_carrier(
    iq: np.ndarray,
    frequency_offset_hz: float,
    phase_offset_degrees: float,
    sampling_frequency_hz: float,
) -> np.ndarray:
    freq_corr = correct_frequency_offset(iq, frequency_offset_hz, sampling_frequency_hz)
    return correct_phase_offset(freq_corr, phase_offset_degrees)
