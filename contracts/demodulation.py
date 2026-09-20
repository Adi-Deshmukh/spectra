"""
SPECTRA Demodulation Contract
"""

from typing import List
from pydantic import BaseModel


class DemodResult(BaseModel):
    modulation: str
    num_symbols: int
    num_bits: int
    demodulated_bits: List[int]
    symbol_error_rate_est: float
