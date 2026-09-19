# SPECTRA — Comprehensive Repository & Codebase Audit

**Project**: SPECTRA  
**Problem Statement**: SIH26147 — Automated Analysis of .IQ and .WAV Files  
**Organization**: National Technical Research Organisation (NTRO)  
**Date**: September 19, 2026  

This document provides a detailed code-level analysis of the `SPECTRA` repository architecture.

---

## 1. SPECTRA Architecture Overview

`SPECTRA` is an end-to-end signal intelligence web platform and Python core engine built with:
- **Backend API**: FastAPI + Uvicorn server, Pydantic schemas, SQLite history persistence.
- **Frontend UI**: React 18 + Vite + TypeScript + Tailwind CSS + Plotly.js charts.
- **DSP Engine**: NumPy + SciPy algorithms for IO, preprocessing, spectral analysis, feature extraction, symbol timing recovery, carrier synchronization, demodulation, matrix deinterleaving, FEC testing, and preamble correlation.
- **ML Engine**: Scikit-Learn `HistGradientBoostingClassifier` models for multi-modal modulation classification.

---

## 2. Directory Layout & Subsystem Responsibilities

### Backend (`backend/`)
- `backend/main.py`: Application entry point, CORS middleware, CORS headers, SQLite database init, synthetic dataset startup trigger.
- `backend/api/analyze.py`: Router for file upload analysis, demo signal analysis, and PDF export.
- `backend/api/generate.py`: Router for synthetic signal generation and demo listing.
- `backend/api/history.py`: Router for fetching SQLite historical records.
- `backend/database/database.py`: SQLite connection manager (`data/analysis_history.db`).

### Python DSP & Analysis Core (`src/`)
- `src/io/`: Formats supported — raw binary IQ (`complex64`, `int16`, `float32`), mono/stereo WAV, and SigMF JSON metadata + payload.
- `src/preprocessing/`: DC offset removal, peak magnitude normalization, Butterworth low-pass filter, polyphase resampler.
- `src/spectrum/`: Shifted FFT spectrum, Welch PSD, 2D STFT spectrogram, constellation points, M2M4 SNR estimator.
- `src/features/`: 20D feature extractor (time domain, IQ domain, frequency domain, higher-order cumulants C40 and C42).
- `src/modulation/`: Multi-modal `ModulationClassifierEngine` handling IQ-only, WAV-only, and Fused IQ+WAV predictions.
- `src/synchronization/`: Frequency and phase rotation math (`carrier_recovery.py`) and symbol timing phase search (`timing_sync.py`).
- `src/demodulation/`: Slicers for BPSK, QPSK, BFSK, 16QAM.
- `src/interleaving/`: Row-write/column-read matrix deinterleaving and autocorrelation depth search.
- `src/fec/`: Hard-decision Viterbi decoder (rate 1/2, K=7) and BER hypothesis evaluator.
- `src/correlation/`: Preamble cross-correlation matcher against standard Barker and alternating sync words.
- `src/analysis/analyzer.py`: Master orchestrator `SpectraAnalyzer` executing the pipeline synchronously and returning `AnalysisResult`.
- `src/analysis/reporting.py`: PDF analyst report compiler using ReportLab.

### Frontend (`frontend/`)
- `frontend/src/App.tsx`: Main application shell with navbar, demo bar, and tab navigation.
- `frontend/src/pages/`: `DashboardPage`, `AnalyzePage`, `HistoryPage`, `DatasetPage`, `ModelInfoPage`, `AboutPage`.
- `frontend/src/charts/`: Interactive Plotly charts for Time Domain, Frequency Domain, Spectrogram, and Constellation plots.
- `frontend/src/services/api.ts`: Fetch API client connecting UI components to FastAPI backend.
