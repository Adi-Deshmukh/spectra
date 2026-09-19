# SPECTRA — Six-Person Team Ownership & Technical Context

This document defines explicit file/directory ownership, current implementation state, input/output contracts, modification rules, known risks, and required unit tests for each member of the six-person development team.

---

## 1. SRIKAR — DSP / RF Engine Lead

- **Owned Subsystems**: Preprocessing, Spectral Analysis, Synchronization Engine.
- **Owned Files**:
  - [`src/preprocessing/preprocessing.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/preprocessing/preprocessing.py)
  - [`src/spectrum/spectrum.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/spectrum/spectrum.py)
  - [`src/synchronization/carrier_recovery.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/carrier_recovery.py)
  - [`src/synchronization/timing_sync.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/timing_sync.py)
- **Current State**:
  - Basic preprocessing (DC offset removal, peak normalization) works.
  - Spectral analysis (FFT, Welch PSD, STFT, M2M4 SNR) works.
  - Frequency/Phase offset math works, but **Costas loop is missing**, and frequency offset estimation before recovery is hardcoded to 0 in `analyzer.py`.
- **Primary Goals**:
  1. Implement automatic carrier frequency offset estimation (e.g. FFT peak of squared/4th-power signal) before carrier recovery.
  2. Implement a true Costas Loop phase/frequency tracking loop.
  3. Implement automatic symbol rate / SPS estimation (e.g. via cyclic spectrum or Gardner/M&M timing error detector) to replace hardcoded `sps=8`.
- **Input Contract**: `samples: np.ndarray` (complex64), `sample_rate: float`.
- **Output Contract**: `synced_samples: np.ndarray` (complex64), `est_freq_offset: float`, `est_sps: int`.
- **DO NOT MODIFY**: Data ingestion parsers in `src/io/` or FastAPI routers in `backend/api/`.
- **Tests to Add**: Unit tests for Costas loop convergence on noisy offset signals; tests for lowpass filter and polyphase resampler.

---

## 2. ADI — Communications & FEC Lead

- **Owned Subsystems**: Symbol Demodulation, Deinterleaving, Forward Error Correction (FEC), Bit Correlation.
- **Owned Files**:
  - [`src/demodulation/demodulators.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/demodulation/demodulators.py)
  - [`src/interleaving/deinterleaving.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/interleaving/deinterleaving.py)
  - [`src/fec/fec.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/fec/fec.py)
  - [`src/correlation/correlation.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/correlation/correlation.py)
- **Current State**:
  - Demodulator slicers exist for BPSK, QPSK, BFSK, 16QAM.
  - Matrix deinterleaver and autocorrelation depth search work.
  - **Viterbi decoder is currently a mock XOR fallback (`p1 ^ p2`)**.
  - Preamble correlation works.
- **Primary Goals**:
  1. Implement a full Viterbi Trellis Decoder for Rate 1/2, K=7 convolutional codes.
  2. Implement 8PSK and 64QAM demodulator slicers.
  3. Implement Reed-Solomon or BCH decoding for non-convolutional codes.
- **Input Contract**: `symbols: np.ndarray` (complex64) or `bits: np.ndarray` (uint8).
- **Output Contract**: `decoded_bits: np.ndarray` (uint8), `ber: float`, `fec_info: dict`.
- **DO NOT MODIFY**: Feature extraction logic in `src/features/` or model loading in `src/modulation/`.
- **Tests to Add**: Trellis traceback verification tests; BER reduction benchmarks across noisy bitstreams.

---

## 3. JAY SIMHA — Analysis & Intelligence Lead

- **Owned Subsystems**: Master Orchestration, Evidence Fusion, Explainability, Data Contracts.
- **Owned Files**:
  - [`src/analysis/analyzer.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/analysis/analyzer.py)
  - [`src/analysis/reporting.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/analysis/reporting.py)
  - [`src/contracts/schemas.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/contracts/schemas.py)
- **Current State**:
  - Synchronous orchestrator `SpectraAnalyzer` coordinates all pipeline steps.
  - Assembles `AnalysisResult` Pydantic model.
  - Generates PDF analyst reports via ReportLab.
- **Primary Goals**:
  1. Resolve schema field names to ensure 100% contract compatibility between backend Pydantic models and frontend TypeScript interfaces.
  2. Enhance evidence scoring and handling of conflicting evidence.
  3. Ensure all DSP estimations (Srikar's frequency offset, Adi's FEC results) are properly weighted in final hypotheses.
- **Input Contract**: File bytes, filename, optional sample rate override.
- **Output Contract**: `AnalysisResult` Pydantic object.
- **DO NOT MODIFY**: Direct numpy DSP formulas inside `src/spectrum/` or model training in `src/modulation/`.
- **Tests to Add**: Schema serialization unit tests; end-to-end integration tests for ambiguous/noisy signals.

---

## 4. SHABISTA — ML & Data Lead

- **Owned Subsystems**: Feature Extractor, ML Modulation Classifier, Dataset Synthesizer, Model Persistence.
- **Owned Files**:
  - [`src/features/extractor.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/features/extractor.py)
  - [`src/modulation/classifier.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/modulation/classifier.py)
  - [`src/data_gen.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/data_gen.py)
  - [`data/models/*.joblib`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/data/models)
- **Current State**:
  - 20D feature extractor works.
  - HistGradientBoostingClassifier models trained and persisted as `.joblib`.
  - Classifies 7/9 modulations correctly, but misclassifies 4FSK and AM as 2FSK.
  - Scikit-learn version mismatch warning (`1.9.0` vs `1.7.2`).
- **Primary Goals**:
  1. Re-train models using current environment scikit-learn (`1.7.2`) to eliminate unpickling warnings.
  2. Improve dataset synthesis for 4FSK and AM to eliminate 2FSK misclassifications.
  3. Add model evaluation metrics endpoint for frontend Model Info page.
- **Input Contract**: `iq_signal: np.ndarray`, `wav_signal: np.ndarray`, `sample_rate: float`.
- **Output Contract**: Prediction dict (`prediction`, `confidence`, `candidates`, `mode_comparisons`).
- **DO NOT MODIFY**: Demodulation slicers in `src/demodulation/` or carrier recovery math.
- **Tests to Add**: Confusion matrix accuracy benchmarks; feature extraction NaN/Inf handling tests.

---

## 5. LAHARI — Backend & Integration Lead

- **Owned Subsystems**: FastAPI Application Server, API Routers, SQLite Database Manager.
- **Owned Files**:
  - [`backend/main.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/main.py)
  - [`backend/api/analyze.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/api/analyze.py)
  - [`backend/api/generate.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/api/generate.py)
  - [`backend/api/history.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/api/history.py)
  - [`backend/database/database.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/database/database.py)
- **Current State**:
  - FastAPI server starts cleanly.
  - SQLite database persists history records.
  - Endpoints present: `/api/analyze`, `/api/analyze/demo/{id}`, `/api/analyze/export-pdf`, `/api/generate`, `/api/generate/demos`, `/api/history`.
- **Primary Goals**:
  1. Fix `/api/analyze` request parameter names (`file` vs `iq_file`/`wav_file`) to resolve P0 API discrepancy.
  2. Implement missing `/api/model/status` and `/api/model/metrics` endpoints.
  3. Add input file size validation and async file reading limits.
- **Input Contract**: HTTP Requests.
- **Output Contract**: HTTP Responses (JSON / PDF binary).
- **DO NOT MODIFY**: React frontend component state or core DSP mathematical functions.
- **Tests to Add**: `starlette.testclient.TestClient` route tests for all endpoints.

---

## 6. SACHIN — Frontend & Visualization Lead

- **Owned Subsystems**: React / Vite Application, UI Components, Plotly Charts, Frontend API Services.
- **Owned Files**:
  - [`frontend/src/App.tsx`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/frontend/src/App.tsx)
  - [`frontend/src/services/api.ts`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/frontend/src/services/api.ts)
  - [`frontend/src/types/signal.ts`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/frontend/src/types/signal.ts)
  - [`frontend/src/pages/*`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/frontend/src/pages)
  - [`frontend/src/charts/*`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/frontend/src/charts)
- **Current State**:
  - Modern, high-aesthetic React + Tailwind + Lucide UI built.
  - Interactive Plotly charts for Time Domain, Spectrum, Spectrogram, Constellation.
  - **Contains P0 API contract discrepancy in `services/api.ts` preventing live backend data rendering.**
- **Primary Goals**:
  1. Align `frontend/src/services/api.ts` and `frontend/src/types/signal.ts` with backend `AnalysisResult` response structure.
  2. Update footer/header strings from legacy name (`SIGNALFUSION`) to `SPECTRA`.
  3. Fix PDF export button URL calling `/api/analyze/export-pdf`.
- **Input Contract**: API JSON responses from backend.
- **Output Contract**: Interactive DOM / React components.
- **DO NOT MODIFY**: Python files in `src/` or `backend/`.
- **Tests to Add**: React component snapshot/unit tests; API response mock rendering tests.
