"""
SPECTRA Shared Pydantic Data Contracts & Schemas
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class SignalMetadata(BaseModel):
    filename: str
    file_type: str
    file_size_bytes: int
    duration_seconds: float
    sample_rate: float
    center_frequency: float = 0.0
    channels: int = 1
    sample_format: str


class Hypothesis(BaseModel):
    hypothesis_type: str  # "modulation", "fec", "interleaving"
    label: str
    score: float
    confidence: str  # "HIGH", "MEDIUM", "LOW"
    evidence: List[Dict[str, Any]] = Field(default_factory=list)


class DemodResult(BaseModel):
    modulation: str
    num_symbols: int
    num_bits: int
    demodulated_bits: List[int]
    symbol_error_rate_est: float


class DecodeResult(BaseModel):
    fec_scheme: str
    confidence: float
    corrected_bits: List[int]
    ber_before: float
    ber_after: float


class CorrelationResult(BaseModel):
    detected_preamble: Optional[str] = None
    correlation_peak: float = 0.0
    frame_sync: bool = False


class AnalysisResult(BaseModel):
    id: str
    timestamp: str
    filename: str
    metadata: SignalMetadata
    snr_db: float
    occupied_bandwidth_hz: float
    estimated_symbol_rate: float
    modulation_candidates: List[Hypothesis]
    top_modulation: str
    modulation_confidence: float
    synchronization_status: Dict[str, Any]
    fec_candidate: Dict[str, Any]
    interleaving_candidate: Dict[str, Any]
    demodulated_bits_sample: List[int]
    evidence_breakdown: List[Dict[str, Any]]
    time_domain: Dict[str, Any]
    freq_domain: Dict[str, Any]
    spectrogram: Dict[str, Any]
    constellation: Dict[str, Any]
    ground_truth_comparison: Optional[Dict[str, Any]] = None
