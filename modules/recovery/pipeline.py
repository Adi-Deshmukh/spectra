"""
SPECTRA Bit Recovery, Deinterleaving & FEC Pipeline
"""

from typing import Dict, Any
import numpy as np

from modules.recovery.interleaving.block import deinterleave_matrix
from modules.recovery.fec.convolutional import evaluate_fec_hypothesis
from modules.recovery.correlation.preamble import find_preamble
from modules.recovery.correlation.periodicity import detect_interleaver_periodicity


class RecoveryPipeline:
    """Orchestrates bit alignment, deinterleaving, FEC decoding, and correlation."""

    def process_bits(self, raw_bits: np.ndarray) -> Dict[str, Any]:
        # 1. Interleaving Detection & Deinterleaving
        interleaver_info = detect_interleaver_periodicity(raw_bits)
        if interleaver_info.get("rows", 1) > 1 and interleaver_info.get("cols", 1) > 1:
            deinterleaved_bits = deinterleave_matrix(raw_bits, interleaver_info["rows"], interleaver_info["cols"])
        else:
            deinterleaved_bits = raw_bits

        # 2. FEC Evaluation
        fec_info = evaluate_fec_hypothesis(deinterleaved_bits)

        # 3. Correlation & Preamble Search
        corr_info = find_preamble(deinterleaved_bits)

        return {
            "interleaving": interleaver_info,
            "fec": fec_info,
            "correlation": corr_info,
            "bits": deinterleaved_bits
        }
