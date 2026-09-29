"""Hard-decision Viterbi decoder for rate-1/2, K=7, (171,133) code."""

from __future__ import annotations
import numpy as np

_G1 = 0o171
_G2 = 0o133
_CONSTRAINT = 7
_MEMORY = _CONSTRAINT - 1
_STATES = 1 << _MEMORY
_MASK = (1 << _MEMORY) - 1


def _parity(v: int) -> int:
    return v.bit_count() & 1


def _build_tables() -> tuple[np.ndarray, np.ndarray]:
    next_state = np.zeros((_STATES, 2), dtype=np.uint8)
    outputs = np.zeros((_STATES, 2, 2), dtype=np.uint8)

    for state in range(_STATES):
        for bit in (0, 1):
            reg = ((state << 1) | bit) & ((1 << _CONSTRAINT) - 1)
            next_state[state, bit] = reg & _MASK
            outputs[state, bit, 0] = _parity(reg & _G1)
            outputs[state, bit, 1] = _parity(reg & _G2)

    return next_state, outputs


_NEXT_STATE, _OUTPUTS = _build_tables()


def convolutional_encode_half_rate(
    bits: np.ndarray,
    terminate: bool = False,
) -> np.ndarray:
    """Encode bits with K=7, generators 171/133 (octal)."""
    data = np.asarray(bits, dtype=np.uint8) & 1
    state = 0
    stream = list(map(int, data))
    if terminate:
        stream.extend([0] * _MEMORY)

    encoded: list[int] = []
    for bit in stream:
        encoded.extend(_OUTPUTS[state, bit].tolist())
        state = int(_NEXT_STATE[state, bit])
    return np.asarray(encoded, dtype=np.uint8)


def viterbi_decode_half_rate(
    bits: np.ndarray,
    traceback_depth: int = 35,
    terminated: bool = False,
) -> np.ndarray:
    """Decode a hard-decision rate-1/2 K=7 stream with a trellis search."""
    del traceback_depth  # Full traceback is used for deterministic offline decoding.
    received = np.asarray(bits, dtype=np.uint8) & 1
    n_steps = len(received) // 2
    if n_steps == 0:
        return np.array([], dtype=np.uint8)
    received = received[: 2 * n_steps]

    inf = np.iinfo(np.int64).max // 4
    metrics = np.full(_STATES, inf, dtype=np.int64)
    metrics[0] = 0

    prev_states = np.zeros((n_steps, _STATES), dtype=np.int16)
    prev_bits = np.zeros((n_steps, _STATES), dtype=np.uint8)

    for step in range(n_steps):
        pair = received[2 * step:2 * step + 2]
        new_metrics = np.full(_STATES, inf, dtype=np.int64)
        for state in range(_STATES):
            base = int(metrics[state])
            if base >= inf:
                continue
            for bit in (0, 1):
                ns = int(_NEXT_STATE[state, bit])
                expected = _OUTPUTS[state, bit]
                branch = int(np.sum(expected != pair))
                candidate = base + branch
                if candidate < new_metrics[ns]:
                    new_metrics[ns] = candidate
                    prev_states[step, ns] = state
                    prev_bits[step, ns] = bit
        metrics = new_metrics

    final_state = 0 if terminated and metrics[0] < inf else int(np.argmin(metrics))
    decoded = np.zeros(n_steps, dtype=np.uint8)
    state = final_state
    for step in range(n_steps - 1, -1, -1):
        decoded[step] = prev_bits[step, state]
        state = int(prev_states[step, state])

    if terminated and len(decoded) >= _MEMORY:
        decoded = decoded[:-_MEMORY]
    return decoded
