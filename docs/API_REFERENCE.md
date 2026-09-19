# SPECTRA — Backend API Reference

FastAPI application entry point: [`backend/main.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/main.py)  
Default Base URL: `http://localhost:8000`

---

## Endpoint Inventory

### 1. Root Information
- **Method**: `GET`
- **Path**: `/`
- **Response**: `application/json`
```json
{
  "platform": "SPECTRA",
  "description": "Automated Analysis of .IQ and .WAV Files with Explainable AI & Physical DSP Evidence",
  "organization": "National Technical Research Organisation (NTRO)",
  "sih_problem_statement": "SIH26147",
  "status": "Operational"
}
```

---

### 2. Analyze Uploaded File
- **Method**: `POST`
- **Path**: `/api/analyze`
- **Request**: `multipart/form-data`
  - `file`: `UploadFile` (Required) — `.iq`, `.wav`, or `.sigmf-meta` binary payload.
  - `sample_rate`: `float` (Optional) — Override sampling frequency in Hz.
- **Response**: `application/json` (`AnalysisResult` model dump + `processing_time_ms`)
```json
{
  "id": "e4b2d187-84df-41a3-b921-654a4f89d311",
  "timestamp": "2026-09-19T07:32:01.155Z",
  "filename": "demo_qpsk_15db.iq",
  "metadata": {
    "filename": "demo_qpsk_15db.iq",
    "file_type": "IQ",
    "file_size_bytes": 131072,
    "duration_seconds": 0.0164,
    "sample_rate": 1000000.0,
    "center_frequency": 0.0,
    "channels": 2,
    "sample_format": "complex64"
  },
  "snr_db": 16.15,
  "occupied_bandwidth_hz": 248000.0,
  "estimated_symbol_rate": 125000.0,
  "modulation_candidates": [
    {
      "hypothesis_type": "modulation",
      "label": "QPSK",
      "score": 0.98,
      "confidence": "HIGH",
      "evidence": [...]
    }
  ],
  "top_modulation": "QPSK",
  "modulation_confidence": 98.5,
  "synchronization_status": {
    "carrier_sync": "Costas Loop Active",
    "timing_sync": "Symbol Sampled (8 sps)",
    "frequency_offset_hz": 0.0
  },
  "fec_candidate": {
    "scheme": "Convolutional (Rate 1/2, K=7)",
    "confidence": 0.92,
    "ber_before": 0.04,
    "ber_after": 0.004
  },
  "interleaving_candidate": {
    "pattern": "Matrix 16x16",
    "rows": 16,
    "cols": 16,
    "confidence": 0.95
  },
  "demodulated_bits_sample": [0, 1, 1, 0, 1, 1, 0, 0],
  "evidence_breakdown": [...],
  "processing_time_ms": 1553.64
}
```

---

### 3. Analyze Synthetic Demo Signal
- **Method**: `GET`
- **Path**: `/api/analyze/demo/{demo_id}`
- **Path Parameter**: `demo_id` (e.g., `demo_qpsk_15db`)
- **Response**: `application/json` (`AnalysisResult` dict)

---

### 4. Export PDF Report
- **Method**: `POST`
- **Path**: `/api/analyze/export-pdf`
- **Request Body**: `application/json` (Analysis report dictionary)
- **Response**: `application/pdf` binary stream

---

### 5. Generate Synthetic Custom Signal
- **Method**: `POST`
- **Path**: `/api/generate`
- **Request Body**: `application/json`
```json
{
  "modulation": "QPSK",
  "snr_db": 15.0,
  "fec_scheme": "Convolutional",
  "interleaving_pattern": "16x16 Matrix",
  "sample_rate": 1000000.0,
  "freq_offset": 500.0
}
```
- **Response**: `application/json` (`{"status": "success", "ground_truth": {...}, "sample_count": 16384}`)

---

### 6. List Available Demo Signals
- **Method**: `GET`
- **Path**: `/api/generate/demos`
- **Response**: `application/json` (`{"demo_signals": ["demo_16qam_20db", "demo_2fsk_10db", ...]}`)

---

### 7. Fetch Analysis History
- **Method**: `GET`
- **Path**: `/api/history`
- **Query Parameter**: `limit` (default: 50)
- **Response**: `application/json` (`{"history": [...]}`)

---

### 8. Fetch Single History Record Detail
- **Method**: `GET`
- **Path**: `/api/history/{record_id}`
- **Path Parameter**: `record_id` (integer)
- **Response**: `application/json` (Database record including parsed `report_json`)
