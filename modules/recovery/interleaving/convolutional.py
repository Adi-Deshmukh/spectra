"""Convolutional interleaver/deinterleaver primitives.

The deinterleaver assumes a commutator with a fixed number of arms and uniform
branch delay step. The transmitter's exact phase/alignment convention must
match; this primitive does not identify those parameters automatically.
"""

from __future__ import annotations
import numpy as np


def deinterleave_convolutional(bits: np.ndarray, branches: int, delay_step: int) -> np.ndarray:
    if branches <= 0 or delay_step < 0:
        raise ValueError("branches must be > 0 and delay_step must be >= 0")
    data = np.asarray(bits, dtype=np.uint8) & 1
    streams = [data[i::branches].copy() for i in range(branches)]

    # Reverse the transmitter's ramped delays.
    recovered = []
    for arm, stream in enumerate(streams):
        delay = (branches - 1 - arm) * delay_step
        recovered.append(stream[min(delay, len(stream)):])

    # Reassemble in commutator order rather than concatenating branches.
    out: list[int] = []
    cursor = [0] * branches
    while True:
        emitted = False
        for arm, stream in enumerate(recovered):
            if cursor[arm] < len(stream):
                out.append(int(stream[cursor[arm]]))
                cursor[arm] += 1
                emitted = True
        if not emitted:
            break
    return np.asarray(out, dtype=np.uint8)
