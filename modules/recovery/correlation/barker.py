"""
SPECTRA Barker Code Correlation
"""

import numpy as np
from typing import Dict, Any, List

BARKER_CODES: Dict[str, List[int]] = {
    "BARKER_2": [1, 0],
    "BARKER_3": [1, 1, 0],
    "BARKER_4": [1, 1, 0, 1],
    "BARKER_5": [1, 1, 1, 0, 1],
    "BARKER_7": [1, 1, 1, 0, 0, 1, 0],
    "BARKER_11": [1, 1, 1, 0, 0, 0, 1, 0, 0, 1, 0],
    "BARKER_13": [1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 1, 0, 1],
}


def correlate_barker(bits: np.ndarray, code_name: str = "BARKER_13") -> np.ndarray:
    pattern = BARKER_CODES.get(code_name, BARKER_CODES["BARKER_13"])
    if len(bits) < len(pattern):
        return np.array([0.0])

    b_arr = np.where(bits > 0, 1.0, -1.0)
    p_arr = np.where(np.array(pattern) > 0, 1.0, -1.0)

    corr = np.correlate(b_arr, p_arr, mode="valid")
    return corr / len(pattern)
