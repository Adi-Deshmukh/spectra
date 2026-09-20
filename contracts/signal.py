"""
SPECTRA Signal Metadata Contract
"""

from pydantic import BaseModel


class SignalMetadata(BaseModel):
    filename: str
    file_type: str
    file_size_bytes: int
    duration_seconds: float
    sample_rate: float
    center_frequency: float = 0.0
    channels: int = 1
    sample_format: str
