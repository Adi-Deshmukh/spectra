"""SPECTRA Signal Metadata Contract."""

from typing import Optional
from pydantic import BaseModel


class SignalMetadata(BaseModel):
    filename: str
    file_type: str = "IQ"
    format: str = "IQ"
    file_size_bytes: int = 0
    sample_count: int = 0
    duration_seconds: float = 0.0
    sample_rate: float = 0.0
    sample_rate_source: str = "Unknown"
    center_frequency: Optional[float] = None
    channels: int = 1
    sample_format: str = "complex64"
    datatype: str = "complex64"
    metadata_source: str = "Unknown"
