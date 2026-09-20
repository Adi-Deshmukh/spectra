"""
SPECTRA Deinterleaving Module
"""

from modules.recovery.interleaving.block import deinterleave_matrix
from modules.recovery.correlation.periodicity import detect_interleaver_periodicity

__all__ = [
    "deinterleave_matrix",
    "detect_interleaver_periodicity",
]
