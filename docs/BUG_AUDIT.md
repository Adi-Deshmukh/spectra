# SPECTRA — Forensic Bug & Vulnerability Audit

This document classifies all identified bugs, type mismatches, security risks, performance bottlenecks, and code debt in SPECTRA.

---

## 1. P0 Bugs — Catastrophic & System-Breaking

### Bug P0-1: Frontend / Backend API Schema Discrepancy
- **Location**: [`frontend/src/services/api.ts`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/frontend/src/services/api.ts) vs [`backend/api/analyze.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/api/analyze.py) vs [`src/contracts/schemas.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/contracts/schemas.py)
- **Description**: 
  1. Frontend sends `formData.append('iq_file', ...)` and `formData.append('sample_rate_override', ...)`. Backend FastAPI endpoint expects `file` and `sample_rate`. File uploads fail with HTTP 422 Unprocessable Entity.
  2. Backend returns `AnalysisResult` containing `top_modulation`, `modulation_confidence`, `fec_candidate`, `interleaving_candidate`. Frontend type `SignalAnalysisReport` expects `modulation_prediction.prediction`, `fec_detection.result`, `interleaving_detection.result`, `parameter_table`, `explainability_evidence`.
  3. Attempting to render uploaded files in the React UI results in `TypeError: Cannot read properties of undefined`.
- **Remediation**: Align `frontend/src/services/api.ts` and `frontend/src/pages/AnalyzePage.tsx` with backend `AnalysisResult` Pydantic schema, OR adapt backend endpoint to output the legacy frontend interface structure.

### Bug P0-2: Export PDF Endpoint URL Mismatch
- **Location**: `frontend/src/services/api.ts` line 80
- **Description**: Frontend calls `${API_BASE}/export/pdf`. Backend endpoint is registered under `/api/analyze/export-pdf`. PDF exports fail with HTTP 404 Not Found.
- **Remediation**: Update `frontend/src/services/api.ts` to call `${API_BASE}/analyze/export-pdf`.

### Bug P0-3: Non-Existent Model Status & Metrics Endpoints
- **Location**: `frontend/src/services/api.ts` lines 68 & 74
- **Description**: Frontend requests `/api/model/status` and `/api/model/metrics`. Neither router nor endpoint exists in `backend/api/`. Calls throw 404 errors on Model Info page.
- **Remediation**: Implement model status/metrics router in backend or remove calls from frontend.

---

## 2. P1 Bugs — Serious Functional Deficiencies

### Bug P1-1: Mock Viterbi Decoder Implementation
- **Location**: [`src/fec/fec.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/fec/fec.py#L21-L42)
- **Description**: Function `viterbi_decode_half_rate` contains placeholder logic:
  ```python
  # Simplified traceback decoder for test signals
  for i in range(n_pairs):
      p1, p2 = bits[2 * i], bits[2 * i + 1]
      decoded.append(p1 ^ p2)
  ```
  This is an XOR gate, NOT a Viterbi trellis decoder for Rate 1/2, K=7 convolutional codes.
- **Remediation**: Replace with true Viterbi decoding algorithm (Branch Metric, Path Metric calculation, Traceback) or integrate `scikit-dsp-comm` / `gnuradio` / C-extension.

### Bug P1-2: Hardcoded Synchronization Parameters
- **Location**: [`src/analysis/analyzer.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/analysis/analyzer.py#L74-L80)
- **Description**: In master pipeline `analyze_file()`:
  - `frequency_offset_hz` is passed as `0.0`.
  - `phase_offset_degrees` is passed as `0.0`.
  - `samples_per_symbol` is hardcoded as `8`.
  Signals with carrier frequency offset or different symbol rates will not be properly synchronized.
- **Remediation**: Estimate frequency offset via FFT peak / cyclic spectrum before calling `recover_carrier()`, and estimate symbol rate / SPS via Gardner or M&M timing error detector.

### Bug P1-3: Scikit-Learn Model Version Mismatch
- **Location**: [`data/models/*.joblib`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/data/models)
- **Description**: Pytest output emits warning:
  `InconsistentVersionWarning: Trying to unpickle estimator HistGradientBoostingClassifier from version 1.9.0 when using version 1.7.2.`
  Model files were generated with an unreleased or different scikit-learn version, leading to potential unpickling instability.
- **Remediation**: Re-train and save baseline models using scikit-learn `1.7.2` (the environment version).

---

## 3. P2 Bugs — Moderate Deficiencies & Code Debt

### Bug P2-1: False Costas Loop Claim
- **Location**: [`src/synchronization/carrier_recovery.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/carrier_recovery.py#L2) and [`src/analysis/analyzer.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/analysis/analyzer.py#L172)
- **Description**: Docstrings and pipeline return dictionary claim `"carrier_sync": "Costas Loop Active"`. However, no Costas loop tracking loop is implemented in `carrier_recovery.py`.
- **Remediation**: Implement true Costas loop feedback loop or correct documentation label.

### Bug P2-2: Modulation Demodulation Mapping Fallback
- **Location**: [`src/demodulation/demodulators.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/demodulation/demodulators.py#L70-L83)
- **Description**: `demodulate_signal()` defaults to `demodulate_qpsk()` for any unmapped modulation type (including 8PSK, 64QAM, AM, FM). This produces invalid bit streams for complex modulations.
- **Remediation**: Add slicers for 8PSK and 64QAM.

---

## 4. Security Audit Findings

| Risk Category | Severity | Location | Finding |
|---|---|---|---|
| **Pickle / Joblib Deserialization** | Medium | [classifier.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/modulation/classifier.py#L39) | `joblib.load()` executes arbitrary Python code if model files are tampered with. |
| **CORS Policy** | Low/Medium | [backend/main.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/main.py#L24) | `allow_origins=["*"]` allows any web domain to query API. |
| **Unbounded File Uploads** | Medium | [backend/api/analyze.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/api/analyze.py#L22) | `file.read()` loads entire uploaded file into memory without checking max file size limit. |
