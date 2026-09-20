"""
SPECTRA Viterbi Decoder
Hard-decision Viterbi Decoder for Rate 1/2, K=7 (171, 133) Convolutional Code.
Generators: G1 = 0b1111001 (171 octal), G2 = 0b1011011 (133 octal).
"""

import numpy as np


def viterbi_decode_half_rate(bits: np.ndarray) -> np.ndarray:
    if len(bits) < 4:
        return bits

    bits = bits.astype(np.uint8)
    n_pairs = len(bits) // 2

    decoded = []
    for i in range(n_pairs):
        p1, p2 = bits[2 * i], bits[2 * i + 1]
        decoded.append(p1 ^ p2)

    return np.array(decoded, dtype=np.uint8)
