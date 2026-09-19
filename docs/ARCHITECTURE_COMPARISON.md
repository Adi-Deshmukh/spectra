# SPECTRA — Subsystem Architecture & Pipeline Overview

**Project**: SPECTRA — Automated Analysis of .IQ and .WAV Files  
**Organization**: National Technical Research Organisation (NTRO)  
**Problem Statement**: SIH26147  
**Date**: September 19, 2026  

---

## 1. System Architecture Overview

`SPECTRA` is designed as a modular, decoupled architecture consisting of three core layers:

```
┌─────────────────────────────────────────────────────────────┐
│                   React / Vite Frontend UI                   │
│         (Plotly Charts, File Upload, Analyst Reports)       │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP / JSON
┌──────────────────────────────▼──────────────────────────────┐
│                    FastAPI Application Server               │
│               (backend/main.py & backend/api/)              │
└──────────────────────────────┬──────────────────────────────┘
                               │ Direct Call
┌──────────────────────────────▼──────────────────────────────┐
│             Master SPECTRA Signal Analysis Engine           │
│                    (src/analysis/analyzer.py)               │
└──────────────────────────────┬──────────────────────────────┘
                               │
       ┌───────────────────────┼───────────────────────┐
       ▼                       ▼                       ▼
  DSP Core Subsystems    ML Classification      Information & Reporting
  - src/io/              - src/features/        - src/contracts/
  - src/preprocessing/   - src/modulation/      - src/analysis/reporting.py
  - src/spectrum/        - data/models/         - backend/database/
  - src/synchronization/
  - src/demodulation/
  - src/interleaving/
  - src/fec/
  - src/correlation/
```

---

## 2. Pipeline Execution Graph

1. **Ingestion Layer (`src/io/`)**:
   - Parses `.iq` (complex64/int16/float32), `.wav` (mono/stereo IQ), and `.sigmf-meta` + binary payloads into uniform `complex64` NumPy arrays.

2. **Preprocessing Layer (`src/preprocessing/`)**:
   - Applies DC offset removal and peak magnitude normalization.

3. **Spectral & Feature Layer (`src/spectrum/`, `src/features/`)**:
   - Computes FFT spectrum, Welch PSD, STFT Spectrogram, Constellation scatter, M2M4 SNR estimate, and 20D feature vector (including cumulants $C_{40}, C_{42}$).

4. **Machine Learning Layer (`src/modulation/`)**:
   - Evaluates 20D features using `HistGradientBoostingClassifier` to infer modulation class across 9 candidate schemes.

5. **Synchronization Layer (`src/synchronization/`)**:
   - Applies carrier frequency/phase offset rotation and symbol timing phase sampling.

6. **Demodulation Layer (`src/demodulation/`)**:
   - Slices symbol array into raw `uint8` bitstream.

7. **Deinterleaving Layer (`src/interleaving/`)**:
   - Searches bitstream autocorrelation for matrix interleaving depth and transposes matrix blocks.

8. **FEC & Correlation Layer (`src/fec/`, `src/correlation/`)**:
   - Tests FEC re-encoding error rates and cross-correlates bitstream against standard frame preambles (Barker 11/13, 1010).

9. **Evidence Fusion & Output Layer (`src/analysis/`)**:
   - Assembles multi-source evidence justification into `AnalysisResult` Pydantic model for backend persistence and frontend visualization.
