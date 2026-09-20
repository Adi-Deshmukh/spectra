"""
SPECTRA Bit Correlation & Preamble Detection
"""

from modules.recovery.correlation.preamble import (
    PREAMBLE_CATALOG,
    correlate_bits,
    find_preamble,
)
from modules.recovery.correlation.barker import BARKER_CODES, correlate_barker
from modules.recovery.correlation.periodicity import detect_interleaver_periodicity

__all__ = [
    "PREAMBLE_CATALOG",
    "correlate_bits",
    "find_preamble",
    "BARKER_CODES",
    "correlate_barker",
    "detect_interleaver_periodicity",
]
