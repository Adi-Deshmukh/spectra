"""Conservative bitstream periodicity evidence for interleaver hypotheses."""

from __future__ import annotations
import numpy as np
from typing import Dict, Any


def detect_interleaver_periodicity(bits: np.ndarray) -> Dict[str, Any]:
    data = np.asarray(bits, dtype=np.uint8) & 1
    if len(data) < 64:
        return {
            "pattern": "Unknown / Insufficient Evidence",
            "rows": 1, "cols": 1, "confidence": 0.0,
            "validated": False,
            "reason": "Insufficient bit depth",
        }

    centered = data.astype(np.float32) - 0.5
    corr = np.correlate(centered, centered, mode="full")[len(data) - 1:]
    if corr[0] <= 1e-12:
        return {
            "pattern": "None / Insufficient Evidence",
            "rows": 1, "cols": 1, "confidence": 0.0,
            "validated": False,
            "reason": "No measurable bit variance",
        }

    corr = corr / corr[0]
    lags = np.arange(4, min(128, len(corr)))
    if len(lags) == 0:
        return {
            "pattern": "Unknown / Insufficient Evidence",
            "rows": 1, "cols": 1, "confidence": 0.0,
            "validated": False,
            "reason": "Insufficient periodicity search range",
        }

    peak_lag = int(lags[np.argmax(np.abs(corr[lags]))])
    peak = float(np.abs(corr[peak_lag]))
    if peak < 0.35:
        return {
            "pattern": "None / Insufficient Evidence",
            "rows": 1, "cols": 1, "confidence": 0.0,
            "validated": False,
            "reason": "No strong periodicity observed",
        }

    return {
        "pattern": f"Matrix candidate at lag {peak_lag}",
        "rows": peak_lag,
        "cols": peak_lag,
        "confidence": round(float(np.clip((peak - 0.35) / 0.5, 0.0, 0.8)), 3),
        "validated": False,
        "reason": f"Autocorrelation peak at lag {peak_lag}; candidate only, requires downstream FEC/frame validation",
    }
