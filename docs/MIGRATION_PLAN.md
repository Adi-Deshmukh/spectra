# SPECTRA — Subsystem Architecture & Implementation Plan

**Project**: SPECTRA — Automated Analysis of .IQ and .WAV Files  
**Organization**: National Technical Research Organisation (NTRO)  
**Problem Statement**: SIH26147  
**Date**: September 19, 2026  

---

## 1. System Architecture Goals

The architecture of `SPECTRA` is organized into distinct, testable layers:
1. **Core Layer (`src/`)**: Decoupled Python algorithms for ingestion, preprocessing, spectral DSP, ML feature extraction, modulation classification, carrier sync, demodulation, matrix deinterleaving, FEC testing, preamble correlation, and master pipeline orchestration.
2. **Backend Server Layer (`backend/`)**: FastAPI server handling file uploads, synthetic signal generation, PDF exports, and SQLite history persistence.
3. **Frontend Dashboard Layer (`frontend/`)**: React 18 + Vite + Plotly UI rendering real-time time-domain, frequency-domain, spectrogram, and constellation visualizations.

---

## 2. Implementation & Integration Stages

- **Stage 1**: Foundation setup (`pyproject.toml`, directory layout, Pydantic schemas).
- **Stage 2**: Ingestion parsers (`iq_parser.py`, `wav_parser.py`, `sigmf_parser.py`).
- **Stage 3**: Preprocessing utilities (`remove_dc_offset`, `normalize_signal`).
- **Stage 4**: Spectral analysis engine (`spectrum.py`, FFT, Welch PSD, STFT, M2M4 SNR).
- **Stage 5**: 20D feature extractor (`extractor.py`, cumulants $C_{40}, C_{42}$).
- **Stage 6**: Multi-modal ML classifier engine (`classifier.py`, `data/models/`).
- **Stage 7**: Synchronization & symbol recovery (`carrier_recovery.py`, `timing_sync.py`).
- **Stage 8**: Symbol demodulators (`demodulators.py`, BPSK, QPSK, BFSK, 16QAM).
- **Stage 9**: Deinterleaving & depth search (`deinterleaving.py`).
- **Stage 10**: Forward error correction & Viterbi decoder (`fec.py`).
- **Stage 11**: Bit correlation & preamble search (`correlation.py`).
- **Stage 12**: Master orchestrator `SpectraAnalyzer` (`analyzer.py`) and PDF generator (`reporting.py`).
- **Stage 13**: FastAPI backend server & SQLite database (`backend/main.py`, `backend/database/`).
- **Stage 14**: React + Vite + Plotly frontend dashboard (`frontend/`).
