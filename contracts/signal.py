"""
SPECTRA Signal Metadata Contract
"""

from typing import Optional
from pydantic import BaseModel, Field


class SignalMetadata(BaseModel):
    filename: str
    file_type: str = "IQ"
    format: str = "IQ"
    file_size_bytes: int = 0
    sample_count: int = 0
    duration_seconds: float = 0.0
    sample_rate: float = 1000000.0
    sample_rate_source: str = "Auto-detected"
    center_frequency: Optional[float] = 0.0
    channels: int = 1
    sample_format: str = "complex64"
    datatype: str = "complex64"
    metadata_source: str = "Direct Header / Heuristic"
