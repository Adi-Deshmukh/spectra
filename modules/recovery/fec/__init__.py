"""
SPECTRA Forward Error Correction (FEC) Module
"""

from modules.recovery.fec.viterbi import viterbi_decode_half_rate
from modules.recovery.fec.convolutional import evaluate_fec_hypothesis
from modules.recovery.metrics.ber import calculate_ber

__all__ = [
    "viterbi_decode_half_rate",
    "evaluate_fec_hypothesis",
    "calculate_ber",
]
