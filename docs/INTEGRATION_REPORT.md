# SPECTRA — Subsystem Integration Report

**Project**: SPECTRA — Automated Analysis of .IQ and .WAV Files  
**Organization**: National Technical Research Organisation (NTRO)  
**Problem Statement**: SIH26147  
**Date**: September 19, 2026  

---

## 1. Executive Summary

`SPECTRA` is implemented as a unified, standalone repository at `c:\Users\Sachi\Desktop\sih\SPECTRA`. This document summarizes the integration status of all module layers across backend, frontend, DSP, and machine learning components.

---

## 2. Integrated Modules & Architecture

1. **Python Core Engine (`src/`)**:
   - `src/io/`: Parsers for raw binary IQ, stereo/mono WAV, and SigMF JSON metadata.
   - `src/preprocessing/`: DC offset removal and peak magnitude normalization.
   - `src/spectrum/`: FFT, Welch PSD, STFT Spectrogram, Constellation points, M2M4 SNR estimator.
   - `src/features/`: 20D feature vector extraction ($C_{40}, C_{42}$ cumulants).
   - `src/modulation/`: Multi-modal ML classifiers for IQ, WAV, and Fused signals.
   - `src/synchronization/`: Carrier frequency/phase rotation and symbol timing phase recovery.
   - `src/demodulation/`: Symbol slicers for BPSK, QPSK, BFSK, 16QAM.
   - `src/interleaving/`: Matrix deinterleaving and autocorrelation depth detection.
   - `src/fec/`: BER estimation and hard-decision Viterbi decoder.
   - `src/correlation/`: Preamble cross-correlation matcher.
   - `src/analysis/analyzer.py`: Master `SpectraAnalyzer` orchestrator.

2. **FastAPI Application Server (`backend/`)**:
   - Registered routers: `/api/analyze`, `/api/generate`, `/api/history`.
   - Database manager: `backend/database/database.py` managing SQLite history persistence.

3. **React / Vite Dashboard (`frontend/`)**:
   - React 18 + TypeScript + Tailwind CSS UI shell.
   - Plotly.js chart integrations for Time Domain, Spectrum, Spectrogram, and Constellation plots.

---

## 3. Integration Verification Checklist

- [x] Python test suite (`python -m pytest -v`) executing 12 passing tests.
- [x] FastAPI server startup (`uvicorn backend.main:app`) clean.
- [x] Synthetic dataset generator populates `data/synthetic/` on startup.
- [x] SQLite database schema initialized at `data/analysis_history.db`.
- [x] Master analysis pipeline executes end-to-end in ~1.55s per signal run.
