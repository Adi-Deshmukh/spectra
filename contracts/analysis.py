"""
SPECTRA Analysis Contract
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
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
    synchronization_status: Dict[str, Any] = Field(default_factory=dict)
    fec_candidate: Dict[str, Any] = Field(default_factory=dict)
    interleaving_candidate: Dict[str, Any] = Field(default_factory=dict)
    demodulated_bits_sample: List[int] = Field(default_factory=list)
    evidence_breakdown: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Enriched signal report attributes for UI & analytics
    preprocessing_audit: Dict[str, Any] = Field(default_factory=dict)
    time_domain: Dict[str, Any] = Field(default_factory=dict)
    freq_domain: Dict[str, Any] = Field(default_factory=dict)
    spectrogram: Dict[str, Any] = Field(default_factory=dict)
    constellation: Dict[str, Any] = Field(default_factory=dict)
    snr: Dict[str, Any] = Field(default_factory=dict)
    features: Dict[str, Any] = Field(default_factory=dict)
    inference_mode: str = "IQ Only"
    modulation_prediction: Dict[str, Any] = Field(default_factory=dict)
    fec_detection: Dict[str, Any] = Field(default_factory=dict)
    interleaving_detection: Dict[str, Any] = Field(default_factory=dict)
    parameter_table: List[Dict[str, Any]] = Field(default_factory=list)
    explainability_evidence: List[Dict[str, Any]] = Field(default_factory=list)
    analysis_evidence: List[Dict[str, Any]] = Field(default_factory=list)
    conflicting_evidence: bool = False
    is_demo_signal: bool = False
    processing_time_ms: float = 0.0
    ground_truth_comparison: Optional[Dict[str, Any]] = None
    recovery_trace: Dict[str, Any] = Field(default_factory=dict)
    final_recovery: Dict[str, Any] = Field(default_factory=dict)
