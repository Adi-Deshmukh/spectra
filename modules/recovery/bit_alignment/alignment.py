"""
SPECTRA Bit Alignment Module (Target Architecture Placeholder)
"""

import numpy as np


def align_bitstream(bits: np.ndarray, word_length: int = 8) -> np.ndarray:
    """Align raw bits into byte/word boundaries."""
    if len(bits) == 0 or word_length <= 0:
        return bits
    valid_len = (len(bits) // word_length) * word_length
    return bits[:valid_len]
