# NEXT DEVELOPMENT ROADMAP — TEAM ASSIGNMENTS

**Project:** SIH26147 — SPECTRA  
**Date:** September 19, 2026  

This document provides exact, actionable next steps for each of the 6 team members building upon the SPECTRA baseline.

---

## 1. SRIKAR — DSP / RF / RECEIVER
- **Status**: Preprocessing, FFT, PSD, STFT, M2M4 SNR, Costas loop, and symbol timing recovery baseline integrated into `src/preprocessing/`, `src/spectrum/`, and `src/synchronization/`.
- **Next Development Tasks**:
  1. Add Gardner timing error detector (TED) loop to refine `src/synchronization/timing_sync.py` for continuous streaming signals.
  2. Implement fractional resampler in `src/preprocessing/preprocessing.py` for arbitrary sample-rate mismatches.
  3. Add unit tests for non-zero center frequency downconversion in `src/io/iq_parser.py`.

---

## 2. ADI — COMMUNICATIONS / SIGNAL RECOVERY
- **Status**: Matrix deinterleaver, autocorrelation periodicity test, Viterbi rate 1/2 decoder, BER calculator, and preamble search baseline integrated into `src/interleaving/`, `src/fec/`, and `src/correlation/`.
- **Next Development Tasks**:
  1. Expand `src/fec/fec.py` with soft-decision Viterbi decoding and Reed-Solomon $(255, 223)$ decoding.
  2. Implement convolutional interleaving and helical interleaving patterns in `src/interleaving/deinterleaving.py`.
  3. Add support for Barker-13 and IEEE 802.15.4 preamble frame synchronization in `src/correlation/correlation.py`.

---

## 3. JAY SIMHA — ANALYSIS / INTELLIGENCE
- **Status**: Intelligence orchestrator, evidence fusion engine, and PDF/JSON report generation integrated into `src/analysis/`.
- **Next Development Tasks**:
  1. Refine joint evidence likelihood weighting ($P(\text{Modulation} | \text{DSP}, \text{ML})$) in `src/analysis/analyzer.py`.
  2. Add `"UNKNOWN"` fallback triggers when signal SNR is below $-3.0$ dB or constellation variance exceeds threshold.
  3. Enhance PDF report layout in `src/analysis/reporting.py` with embedded constellation scatter thumbnail graphics.

---

## 4. SHABISTA — ML / DATA
- **Status**: Pre-trained Random Forest / HistGradientBoosting classifiers for 9 modulation classes loaded in `src/modulation/`, and synthetic signal generator ready in `src/data_gen.py`.
- **Next Development Tasks**:
  1. Expand synthetic dataset generator in `src/data_gen.py` with Rayleigh & Rician fading channel models.
  2. Train SNR-specific classifier models (High SNR vs Low SNR) and evaluate confusion matrices.
  3. Save trained model metrics and confusion matrix JSON artifacts in `data/models/`.

---

## 5. LAHARI — BACKEND / INTEGRATION
- **Status**: FastAPI backend with CORS, REST routers (`/api/analyze`, `/api/generate`, `/api/history`), and SQLite database integrated into `backend/`.
- **Next Development Tasks**:
  1. Add chunked file upload streaming in `backend/api/analyze.py` for multi-gigabyte IQ files.
  2. Implement async background task handling for long-running analysis jobs.
  3. Write OpenAPI integration tests in `tests/test_api.py`.

---

## 6. SACHIN — FRONTEND / VISUALIZATION
- **Status**: React 18 + Vite + Plotly + Tailwind UI with 1-click presentation demo bar, waveform, PSD, spectrogram, constellation, parameter cards, and PDF export integrated in `frontend/`.
- **Next Development Tasks**:
  1. Add Synchronization Before/After comparison view card in `frontend/src/pages/AnalyzePage.tsx`.
  2. Add Demodulated Bit Stream Inspector modal with preamble highlighting.
  3. Polish UI responsive layout for 4K presentation screens.
