# API CONTRACTS & SCHEMAS — SPECTRA

**Project:** SIH26147 — SPECTRA Integration  
**Date:** September 19, 2026  

---

## Shared Data Models

All components communicate through strictly validated Pydantic data schemas in `src/contracts/`.

### 1. `SampleBuffer`
```python
class SampleBuffer(BaseModel):
    samples: np.ndarray  # Complex128/Complex64 or Float32 array
    sample_rate: float
    center_frequency: float = 0.0
    channels: int = 1
    dtype: str = "complex64"
    metadata: Dict[str, Any] = Field(default_factory=dict)
```

### 2. `SignalMetadata`
```python
class SignalMetadata(BaseModel):
    filename: str
    file_type: str
    file_size_bytes: int
    duration_seconds: float
    sample_rate: float
    center_frequency: float = 0.0
    channels: int = 1
    sample_format: str
```

### 3. `Hypothesis`
```python
class Hypothesis(BaseModel):
    hypothesis_type: str  # "modulation", "fec", "interleaving"
    label: str            # e.g., "QPSK", "Convolutional (1/2, K=7)"
    score: float          # 0.0 to 1.0
    confidence: str       # "HIGH", "MEDIUM", "LOW"
    evidence: List[Dict[str, Any]]
```

### 4. `AnalysisResult`
```python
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
```
