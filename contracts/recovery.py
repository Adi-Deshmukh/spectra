"""
SPECTRA Recovery Contract
"""

from typing import List
from pydantic import BaseModel


class DecodeResult(BaseModel):
    fec_scheme: str
    confidence: float
    corrected_bits: List[int]
    ber_before: float
    ber_after: float
