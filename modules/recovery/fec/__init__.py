"""
SPECTRA Forward Error Correction (FEC) Module
"""

from modules.recovery.fec.viterbi import viterbi_decode_half_rate
from modules.recovery.fec.convolutional import evaluate_fec_hypothesis
from modules.recovery.fec.reed_solomon import decode_reed_solomon
from modules.recovery.fec.ldpc import decode_ldpc_min_sum
from modules.recovery.fec.concatenated import decode_concatenated
from modules.recovery.fec.detector import evaluate_fec_candidates
from modules.recovery.metrics.ber import calculate_ber

__all__ = [
    "viterbi_decode_half_rate",
    "evaluate_fec_hypothesis",
    "calculate_ber",
    "decode_reed_solomon",
    "decode_ldpc_min_sum",
    "decode_concatenated",
    "evaluate_fec_candidates",
]
