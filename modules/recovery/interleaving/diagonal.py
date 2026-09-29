"""Diagonal block deinterleaver primitive."""

from __future__ import annotations
import numpy as np


def deinterleave_diagonal(bits: np.ndarray, rows: int, cols: int) -> np.ndarray:
    """Undo a diagonal readout of row-major blocks.

    The exact permutation must match the transmitter's diagonal convention;
    this helper uses diagonals of constant row+column index.
    """
    if rows <= 0 or cols <= 0:
        raise ValueError("rows and cols must be positive")
    data = np.asarray(bits, dtype=np.uint8) & 1
    block_size = rows * cols
    if len(data) < block_size:
        return data.copy()

    blocks = len(data) // block_size
    output = np.empty(blocks * block_size, dtype=np.uint8)
    for block_idx in range(blocks):
        encoded = data[block_idx * block_size:(block_idx + 1) * block_size]
        matrix = np.empty((rows, cols), dtype=np.uint8)
        k = 0
        for diagonal in range(rows + cols - 1):
            for row in range(rows):
                col = diagonal - row
                if 0 <= col < cols:
                    matrix[row, col] = encoded[k]
                    k += 1
        output[block_idx * block_size:(block_idx + 1) * block_size] = matrix.reshape(-1)
    return output
