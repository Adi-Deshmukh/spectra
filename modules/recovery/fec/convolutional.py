"""Convolutional FEC hypothesis testing."""

from __future__ import annotations
import numpy as np
from typing import Dict, Any
from modules.recovery.fec.viterbi import viterbi_decode_half_rate, convolutional_encode_half_rate


def evaluate_fec_hypothesis(bits: np.ndarray) -> Dict[str, Any]:
    """Evaluate a K=7 rate-1/2 convolutional-code hypothesis conservatively."""
    r = np.asarray(bits, dtype=np.uint8) & 1
    if len(r) < 64 or len(r) % 2:
        return {
            "scheme": "Unknown / Insufficient Evidence",
            "confidence": 0.0,
            "decoder_valid": False,
            "validated": False,
            "residual_codeword_error": None,
            "decoded_bits": [],
            "reason": "Need at least 64 even-length bits",
        }

    decoded = viterbi_decode_half_rate(r)
    reencoded = convolutional_encode_half_rate(decoded)
    usable = min(len(r), len(reencoded))
    residual = float(np.mean(r[:usable] != reencoded[:usable]))

    validated = residual < 0.08
    confidence = float(np.clip((0.20 - residual) / 0.20, 0.0, 0.85))

    return {
        "scheme": "Convolutional (Rate 1/2, K=7)" if validated else "Convolutional candidate",
        "confidence": round(confidence, 3),
        "decoder_valid": bool(validated),
        "validated": bool(validated),
        "residual_codeword_error": round(residual, 4),
        "ber_before": round(residual, 4),
        "ber_after": None,
        "decoded_bits": decoded.tolist(),
        "reason": (
            f"Viterbi trellis is self-consistent; residual codeword error {residual:.3f}"
            if validated
            else
            f"Viterbi hypothesis is not sufficiently self-consistent; residual {residual:.3f}"
        ),
    }
