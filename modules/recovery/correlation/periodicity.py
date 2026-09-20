"""
SPECTRA Interleaver & Bit Stream Periodicity Detection
"""

import numpy as np
from typing import Dict, Any


def detect_interleaver_periodicity(bits: np.ndarray) -> Dict[str, Any]:
    """Autocorrelation periodicity test to infer matrix interleaver depth."""
    if len(bits) < 64:
        return {"pattern": "None Detected", "rows": 1, "cols": 1, "confidence": 0.0, "reason": "Insufficient bit depth"}

    # Autocorrelation of bit sequence
    b_centered = bits.astype(np.float32) - 0.5
    autocorr = np.correlate(b_centered, b_centered, mode="full")[len(bits) - 1 :]
    autocorr = autocorr / (autocorr[0] + 1e-12)

    # Find dominant lag periodicity
    lags = np.arange(4, min(128, len(autocorr)))
    peak_lag = int(lags[np.argmax(np.abs(autocorr[lags]))])
    peak_val = float(np.abs(autocorr[peak_lag]))

    if peak_val > 0.35:
        rows = peak_lag
        cols = peak_lag
        return {
            "pattern": f"Matrix {rows}x{cols}",
            "rows": rows,
            "cols": cols,
            "confidence": round(min(0.95, peak_val * 1.5), 2),
            "reason": f"Autocorrelation peak at lag {peak_lag}"
        }

    return {
        "pattern": "None / Insufficient Evidence",
        "rows": 1,
        "cols": 1,
        "confidence": 0.0,
        "reason": "No strong periodicity observed"
    }
