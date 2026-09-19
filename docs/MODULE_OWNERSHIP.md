# TEAM MODULE OWNERSHIP & RESPONSIBILITIES — SPECTRA

**Project:** SIH26147 — SPECTRA Integration  
**Date:** September 19, 2026  

This document codifies team ownership boundaries across the 6 team members for the SPECTRA codebase.

---

## 1. SRIKAR — DSP / RF / RECEIVER
- **Primary Modules**:
  - `src/io/` (IQ & WAV ingestion, sample format conversions)
  - `src/preprocessing/` (DC offset removal, FIR filtering, normalization, resampling)
  - `src/spectrum/` (FFT, Welch PSD, STFT Spectrogram matrix generation)
  - `src/detection/` (Energy detection, noise floor estimation, burst segmentation)
  - `src/parameter_estimation/` (Bandwidth, symbol rate, carrier frequency estimation)
  - `src/synchronization/` (Costas loop carrier frequency sync, phase sync, Gardner/Mueller-Müller timing sync)
  - `src/demodulation/` (BPSK, QPSK, BFSK, 16QAM symbol slicing primitives)
- **Outputs Provided to Team**: `SampleBuffer`, `SignalFeatures`, `DemodResult`

---

## 2. ADI — COMMUNICATIONS / SIGNAL RECOVERY
- **Primary Modules**:
  - `src/interleaving/` (Matrix & block deinterleaving, periodicity detection via autocorrelation matrix)
  - `src/fec/` (Convolutional coding, Viterbi soft/hard decoding, BER calculation before/after recovery)
  - `src/correlation/` (Bit correlation, preamble matching, frame synchronization)
- **Outputs Provided to Team**: `BitStream`, `DecodeResult`, `CorrelationResult`

---

## 3. JAY SIMHA — ANALYSIS / INTELLIGENCE
- **Primary Modules**:
  - `src/analysis/` (Feature fusion engine, evidence aggregation, confidence scoring, "Why?" explainability engine)
  - `src/reporting/` (PDF and JSON report exporters)
- **Outputs Provided to Team**: `AnalysisResult`, structured evidence cards, report documents

---

## 4. SHABISTA — ML / DATA
- **Primary Modules**:
  - `src/modulation/` (Scikit-Learn Random Forest classifiers for BPSK, QPSK, 8PSK, 2FSK, 4FSK, 16QAM, 64QAM, AM, FM)
  - `data/synthetic/` (Synthetic signal generator script & test corpus creation)
  - `data/models/` (ML model training scripts, evaluation confusion matrices, joblib model persistence)
- **Outputs Provided to Team**: `Hypothesis` candidates, ground truth dataset generators

---

## 5. LAHARI — BACKEND / INTEGRATION
- **Primary Modules**:
  - `backend/` (FastAPI app initialization, CORS configuration, Uvicorn server startup)
  - `backend/api/` (`/api/analyze`, `/api/generate`, `/api/history` REST endpoint routers)
  - `backend/database/` (SQLite analysis history database)
  - `backend/services/` (Analyzer orchestrator service, API error handling, backend test suite)
- **Outputs Provided to Team**: RESTful JSON API endpoints, SQLite history persistence

---

## 6. SACHIN — FRONTEND / VISUALIZATION
- **Primary Modules**:
  - `frontend/src/` (React 18 SPA application)
  - `frontend/src/charts/` (Plotly.js interactive charts for Waveform, Spectrum/PSD, Spectrogram, Constellation)
  - `frontend/src/components/` (Presentation DemoBar, Parameter Cards with origins, Evidence Panel, Sync visualization)
  - `frontend/src/pages/` (`AnalyzePage`, `HistoryPage`, `DatasetPage`, `ModelInfoPage`)
- **Outputs Provided to Team**: High-impact, responsive analyst web interface
