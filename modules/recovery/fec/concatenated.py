"""Composable FEC decoding helpers."""
from __future__ import annotations
from typing import Callable, Any
import numpy as np

def decode_concatenated(bits: np.ndarray, outer_decoder: Callable[[np.ndarray], Any], inner_decoder: Callable[[np.ndarray], Any]) -> dict:
    inner = inner_decoder(np.asarray(bits, dtype=np.uint8) & 1)
    inner_bits = np.asarray(inner.get("decoded_bits", inner.get("corrected_bits", [])), dtype=np.uint8)
    if not inner_bits.size:
        return {"valid": False, "stage": "inner", "inner": inner, "outer": None}
    outer = outer_decoder(inner_bits)
    decoded = np.asarray(outer.get("decoded_bits", outer.get("corrected_bits", [])), dtype=np.uint8)
    return {"valid": bool(outer.get("valid", False)), "stage": "outer", "inner": inner, "outer": outer, "decoded_bits": decoded}
