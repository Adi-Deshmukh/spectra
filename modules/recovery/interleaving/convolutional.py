"""Convolutional interleaver/deinterleaver primitives.

This module provides a deterministic bank-delay deinterleaver. Automatic
identification remains a hypothesis-search problem and is not claimed here.
"""

from __future__ import annotations
import numpy as np


def deinterleave_convolutional(bits: np.ndarray, branches: int, delay_step: int) -> np.ndarray:
    if branches <= 0 or delay_step < 0:
        raise ValueError("branches must be > 0 and delay_step must be >= 0")
    data = np.asarray(bits, dtype=np.uint8) & 1
    branch_streams = [data[i::branches] for i in range(branches)]
    max_len = max((len(x) for x in branch_streams), default=0)
    out: list[int] = []
    for branch, stream in enumerate(branch_streams):
        delay = branch * delay_step
        if delay >= len(stream):
            out.extend(stream.tolist())
        else:
            out.extend(stream[delay:].tolist())
    return np.asarray(out, dtype=np.uint8)
