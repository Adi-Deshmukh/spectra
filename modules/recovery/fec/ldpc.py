"""Generic LDPC min-sum decoder for supplied parity-check matrices."""
from __future__ import annotations
import numpy as np

def decode_ldpc_min_sum(llr: np.ndarray, parity_check: np.ndarray, max_iter: int = 50, normalized: float = 0.8) -> dict:
    y = np.asarray(llr, dtype=np.float64).ravel()
    H = np.asarray(parity_check, dtype=np.uint8)
    if H.ndim != 2 or H.shape[1] != len(y):
        raise ValueError("Parity-check matrix columns must equal LLR length")
    rows, cols = H.shape
    neighbors_r = [np.flatnonzero(H[r]).tolist() for r in range(rows)]
    neighbors_c = [np.flatnonzero(H[:, c]).tolist() for c in range(cols)]
    msg = {(r, c): 0.0 for r in range(rows) for c in neighbors_r[r]}
    for iteration in range(max_iter):
        new_msg = {}
        for r in range(rows):
            cs = neighbors_r[r]
            for c in cs:
                vals = []
                for cc in cs:
                    if cc == c:
                        continue
                    vals.append(float(y[cc]) + sum(msg[(rr, cc)] for rr in neighbors_c[cc] if rr != r))
                signs = np.prod([1.0 if v >= 0 else -1.0 for v in vals] or [1.0])
                mags = sorted(abs(v) for v in vals)
                new_msg[(r, c)] = float(normalized * signs * (mags[0] if mags else 0.0))
        msg = new_msg
        post = np.array([y[c] + sum(msg[(r, c)] for r in neighbors_c[c]) for c in range(cols)])
        bits = (post < 0).astype(np.uint8)
        syndrome = (H.dot(bits) % 2).astype(np.uint8)
        if not np.any(syndrome):
            return {"valid": True, "iterations": iteration + 1, "syndrome_weight": 0, "decoded_bits": bits}
    return {"valid": False, "iterations": max_iter, "syndrome_weight": int(np.count_nonzero(syndrome)), "decoded_bits": bits}
