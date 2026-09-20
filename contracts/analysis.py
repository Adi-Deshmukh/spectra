"""
SPECTRA Analysis Contract
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from contracts.signal import SignalMetadata
from contracts.hypothesis import Hypothesis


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
