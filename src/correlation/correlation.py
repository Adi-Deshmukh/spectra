"""
SPECTRA Bit Correlation & Frame Preamble Discovery
"""

import numpy as np
from typing import Dict, Any, List


# Standard RF Preamble Sync Words (Hex & Binary)
PREAMBLE_CATALOG: Dict[str, List[int]] = {
    "1010_ALT": [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0],
    "BARKER_11": [1, 1, 1, 0, 0, 0, 1, 0, 0, 1, 0],
    "BARKER_13": [1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 1, 0, 1],
    "IEEE_802_15_4": [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 1, 1],
}


def correlate_bits(bits: np.ndarray, pattern: List[int]) -> np.ndarray:
    """Cross-correlate binary bit sequence with reference pattern (-1/+1 mapping)."""
    if len(bits) < len(pattern):
        return np.array([0.0])

    b_arr = np.where(bits > 0, 1.0, -1.0)
    p_arr = np.where(np.array(pattern) > 0, 1.0, -1.0)

    corr = np.correlate(b_arr, p_arr, mode="valid")
    return corr / len(pattern)


def find_preamble(bits: np.ndarray) -> Dict[str, Any]:
    """Scan bit stream against standard preamble catalog."""
    if len(bits) < 16:
        return {"detected": False, "name": "None", "peak_correlation": 0.0, "offset": -1}

    best_name = "None"
    best_corr = 0.0
    best_offset = -1

    for name, pattern in PREAMBLE_CATALOG.items():
        corr = correlate_bits(bits, pattern)
        max_idx = int(np.argmax(np.abs(corr)))
        max_val = float(np.abs(corr[max_idx]))

        if max_val > best_corr:
            best_corr = max_val
            best_name = name
            best_offset = max_idx

    detected = best_corr > 0.75

    return {
        "detected": detected,
        "name": best_name if detected else "None",
        "peak_correlation": round(best_corr, 3),
        "offset": best_offset if detected else -1
    }
