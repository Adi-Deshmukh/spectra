"""
SPECTRA Block / Matrix Deinterleaver
"""

import numpy as np


def deinterleave_matrix(bits: np.ndarray, rows: int, cols: int) -> np.ndarray:
    """Deinterleave block/matrix interleaved bit array (Row-Write, Column-Read)."""
    if len(bits) == 0 or rows <= 0 or cols <= 0:
        return bits
    block_size = rows * cols
    if len(bits) < block_size:
        return bits

    num_blocks = len(bits) // block_size
    usable_bits = bits[: num_blocks * block_size]
    reshaped = usable_bits.reshape((num_blocks, cols, rows))
    deinterleaved = reshaped.transpose((0, 2, 1)).reshape(-1)
    return deinterleaved.astype(np.uint8)
