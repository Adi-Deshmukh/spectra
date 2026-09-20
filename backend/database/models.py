"""
SPECTRA Database Models (Target Architecture Placeholder)
"""

from typing import Optional
from pydantic import BaseModel


class AnalysisRecord(BaseModel):
    id: Optional[int] = None
    timestamp: str
    filename: str
    format: str
    sample_rate: float
    modulation: str
    confidence: float
    fec_scheme: str
    interleaving: str
    snr_db: float
    processing_time_ms: float
    report_json: Optional[dict] = None
