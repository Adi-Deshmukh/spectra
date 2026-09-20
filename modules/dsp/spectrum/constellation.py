"""
SPECTRA Constellation Scatter Analysis
"""

import numpy as np
from typing import Dict, Any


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
