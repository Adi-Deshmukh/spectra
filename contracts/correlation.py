"""
SPECTRA Correlation Contract
"""

from typing import Optional
from pydantic import BaseModel


class CorrelationResult(BaseModel):
    detected_preamble: Optional[str] = None
    correlation_peak: float = 0.0
    frame_sync: bool = False
