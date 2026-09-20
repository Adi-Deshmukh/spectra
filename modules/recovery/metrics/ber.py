"""
SPECTRA Bit Error Rate (BER) Metrics
"""

import numpy as np


def calculate_ber(bits1: np.ndarray, bits2: np.ndarray) -> float:
    """Calculate Bit Error Rate (BER) between two equal-length bit streams."""
    if len(bits1) == 0 or len(bits2) == 0:
        return 0.0
    min_len = min(len(bits1), len(bits2))
    errors = np.sum(bits1[:min_len] != bits2[:min_len])
    return float(errors / min_len)
