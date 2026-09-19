# SPECTRA — Subsystem Feature Matrix

**Project**: SPECTRA — Automated Analysis of .IQ and .WAV Files  
**Organization**: National Technical Research Organisation (NTRO)  
**Problem Statement**: SIH26147  
**Date**: September 19, 2026  

---

## 1. Core Subsystem Implementation Matrix

| Capability | Module File | Status Tag | Verified Feature Behavior |
|---|---|---|---|
| **IQ File Parsing** | `src/io/iq_parser.py` | `[VERIFIED]` | Ingests `complex64`, `complex128`, `int16`, `float32` raw binary streams. |
| **WAV File Parsing** | `src/io/wav_parser.py` | `[VERIFIED]` | Handles mono audio and stereo IQ WAV recordings. |
| **SigMF Metadata** | `src/io/sigmf_parser.py` | `[VERIFIED]` | Parses SigMF JSON global/captures metadata and reconstructs binary IQ payloads. |
| **DC Offset Removal** | `src/preprocessing/preprocessing.py` | `[VERIFIED]` | Subtracts mean of signal. |
| **Peak Normalization** | `src/preprocessing/preprocessing.py` | `[VERIFIED]` | Scales max absolute magnitude to target 1.0. |
| **FFT & Welch PSD** | `src/spectrum/spectrum.py` | `[VERIFIED]` | Computes FFT spectrum and Welch PSD with 99% occupied & -3dB bandwidth calculations. |
| **STFT Spectrogram** | `src/spectrum/spectrum.py` | `[VERIFIED]` | Computes 2D STFT matrix formatted for Plotly heatmap rendering. |
| **Constellation Plot** | `src/spectrum/spectrum.py` | `[VERIFIED]` | Generates raw and normalized I/Q scatter points for UI. |
| **SNR Estimation** | `src/spectrum/spectrum.py` | `[VERIFIED]` | Combines M2M4 moments ($S = \sqrt{2 M_2^2 - M_4}, N = M_2 - S$) with spectral noise floor calculation. |
| **Feature Extraction** | `src/features/extractor.py` | `[VERIFIED]` | Extracts 20D feature vector (Time stats, IQ stats, spectral stats, cumulants $C_{40}, C_{42}$). |
| **Modulation ML** | `src/modulation/classifier.py` | `[VERIFIED]` | HistGradientBoostingClassifier models for IQ, WAV, and Fused signals (9 classes). |
| **Carrier Synchronization** | `src/synchronization/carrier_recovery.py` | `[PARTIAL]` | Frequency/phase rotation implemented; automated estimation before rotation missing. |
| **Symbol Timing Sync** | `src/synchronization/timing_sync.py` | `[VERIFIED]` | Symbol timing phase search and symbol sampling. |
| **Symbol Slicers** | `src/demodulation/demodulators.py` | `[VERIFIED]` | Demodulation slicers for BPSK, QPSK, BFSK, 16QAM. |
| **Matrix Deinterleaver** | `src/interleaving/deinterleaving.py` | `[VERIFIED]` | Row-write / column-read matrix transposition and autocorrelation lag search. |
| **FEC Evaluation** | `src/fec/fec.py` | `[MOCK]` | BER evaluation implemented; Viterbi decoder is a simplified XOR fallback. |
| **Bit Correlation** | `src/correlation/correlation.py` | `[VERIFIED]` | Cross-correlates bitstream against Barker and 1010 preambles. |
| **Evidence Fusion** | `src/analysis/analyzer.py` | `[VERIFIED]` | Aggregates multi-source evidence breakdown into Pydantic output model. |
| **Backend API** | `backend/main.py` | `[VERIFIED]` | FastAPI application with SQLite database persistence and CORS middleware. |
| **Frontend Dashboard** | `frontend/src/*` | `[BROKEN]` | React + Vite UI dashboard (contains P0 API contract discrepancy). |
| **PDF Export** | `src/analysis/reporting.py` | `[VERIFIED]` | Compiles ReportLab PDF analyst reports. |
