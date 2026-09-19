# SPECTRA — Final Forensic Audit Report

**Project**: SPECTRA  
**Problem Statement**: SIH26147 — Automated Analysis of .IQ and .WAV Files  
**Organization**: National Technical Research Organisation (NTRO)  
**Date of Audit**: September 19, 2026  
**Auditor**: Antigravity Technical Lead & Forensic Auditor  

---

## 1. Executive Summary & Audit Status

**AUDIT STATUS**: COMPLETE  
**TEST SUITE STATUS**: 12 PASSED, 0 FAILED (3 Warnings due to Scikit-Learn model version mismatch `1.9.0` vs `1.7.2`)  
**BACKEND**: Operational (FastAPI + Uvicorn + SQLite history)  
**FRONTEND**: Operational UI components (React + Vite + Tailwind), but contains **CRITICAL API DISCREPANCIES** with FastAPI backend endpoints.  

### Core Architecture Findings
- **Data Ingestion**: Multi-format support for raw IQ (`complex64`, `int16`, `complex128`, `float32`), stereo/mono WAV, and SigMF JSON metadata + binary payloads.
- **DSP Core**: Preprocessing (DC offset removal, peak normalization), Spectral Analysis (FFT, Welch PSD, STFT Spectrogram, Constellation, M2M4 SNR estimation), 20D Feature Extraction.
- **ML Core**: `HistGradientBoostingClassifier` models for IQ-only, WAV-only, and Fused IQ+WAV modulation classification (9 classes: BPSK, QPSK, 8PSK, 2FSK, 4FSK, 16QAM, 64QAM, AM, FM).
- **Synchronization**: Frequency and Phase offset correction functions implemented; symbol sampling implemented (fixed 8 samples/symbol). **Costas loop is NOT implemented** (hardcoded placeholder text in pipeline).
- **Demodulation**: Slicers for BPSK, QPSK, BFSK, 16QAM implemented. Integrated into master analysis pipeline.
- **Interleaving**: Row-write / column-read matrix deinterleaving and autocorrelation periodicity detection implemented.
- **FEC**: Hard-decision Viterbi decoder is a **MOCK / SIMPLIFIED** XOR implementation (`p1 ^ p2`). FEC hypothesis evaluation returns mock re-encoded BER metrics.
- **Bit Correlation**: Preamble cross-correlation with catalog (`1010_ALT`, `BARKER_11`, `BARKER_13`, `IEEE_802_15_4`) implemented and verified.
- **Explainability**: Multi-source evidence aggregation (constellation scatter, spectral PSD bandwidth, M2M4 SNR, interleaving autocorrelation, FEC evaluator, preamble correlation) into structured list.

---

## 2. Key Subsystem Status Summary

| Subsystem | Status Tag | Verified Functions / Entry Points | Known Gaps / Issues |
|---|---|---|---|
| **IQ Ingestion** | `[VERIFIED]` | [parse_iq_file](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/iq_parser.py#L11) | Heuristic sample rate defaults to 1 MS/s if omitted. |
| **WAV Ingestion** | `[VERIFIED]` | [parse_wav_file](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/wav_parser.py#L13) | Stereo assumes CH1=I, CH2=Q; Mono assumes real-only signal. |
| **SigMF Ingestion** | `[VERIFIED]` | [parse_sigmf_meta](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/sigmf_parser.py#L25), [reconstruct_iq_from_sigmf](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/sigmf_parser.py#L46) | Handles standard SigMF datatypes (`cf32_le`, `ci16_le`, etc.). |
| **Preprocessing** | `[VERIFIED]` | [remove_dc_offset](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/preprocessing/preprocessing.py#L11), [normalize_signal](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/preprocessing/preprocessing.py#L19) | Lowpass filter and polyphase resampler exist but are NOT called in pipeline. |
| **Spectral Analysis** | `[VERIFIED]` | [analyze_freq_domain](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/spectrum/spectrum.py#L13), [compute_spectrogram](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/spectrum/spectrum.py#L84), [compute_constellation](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/spectrum/spectrum.py#L108), [estimate_snr](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/spectrum/spectrum.py#L124) | M2M4 moments combined with spectral noise floor estimate. |
| **Feature Extraction** | `[VERIFIED]` | [extract_signal_features](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/features/extractor.py#L13) | 20D vector (Time, IQ, Frequency, Cumulants C40/C42). |
| **Modulation ML** | `[VERIFIED]` | [ModulationClassifierEngine](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/modulation/classifier.py#L18) | 7/9 accuracy on synthetic test bench; 4FSK and AM misclassified as 2FSK. |
| **Synchronization** | `[PARTIAL]` | [recover_carrier](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/carrier_recovery.py#L27), [sample_symbols](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/timing_sync.py#L30) | Frequency/Phase offsets hardcoded to 0 in master pipeline. Costas loop missing. |
| **Demodulation** | `[VERIFIED]` | [demodulate_signal](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/demodulation/demodulators.py#L70) | BPSK, QPSK, BFSK, 16QAM slicers functional. |
| **Interleaving** | `[VERIFIED]` | [detect_interleaver_periodicity](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/interleaving/deinterleaving.py#L26), [deinterleave_matrix](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/interleaving/deinterleaving.py#L11) | Matrix deinterleaver and autocorrelation depth search. |
| **FEC** | `[MOCK]` | [viterbi_decode_half_rate](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/fec/fec.py#L21), [evaluate_fec_hypothesis](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/fec/fec.py#L45) | Simplified XOR trace fallback. Reed-Solomon / LDPC missing. |
| **Bit Correlation** | `[VERIFIED]` | [find_preamble](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/correlation/correlation.py#L32) | Barker & alternating preamble correlation. |
| **Intelligence Engine** | `[VERIFIED]` | [SpectraAnalyzer](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/analysis/analyzer.py#L27) | Integrates pipeline steps into `AnalysisResult`. |
| **FastAPI Backend** | `[VERIFIED]` | [backend/main.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/main.py#L16) | Upload, Demo, History, Export PDF endpoints operational. |
| **SQLite DB** | `[VERIFIED]` | [backend/database/database.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/database/database.py#L16) | Persists analysis runs and reports in `data/analysis_history.db`. |
| **React Frontend** | `[BROKEN]` | [frontend/src/App.tsx](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/frontend/src/App.tsx#L13) | UI exists, but API contracts in `frontend/src/services/api.ts` mismatch FastAPI schema. |

---

## 3. Top Critical Issues Requiring Attention

1. **[P0] Frontend-Backend API Schema Mismatch**: Frontend `api.ts` expects `/api/analyze` to accept `iq_file` and `wav_file`, but FastAPI expects `file`. Frontend expects `AnalysisReport` with `modulation_prediction.prediction`, while backend returns `AnalysisResult` with `top_modulation`.
2. **[P0] Mock Viterbi Decoder**: `viterbi_decode_half_rate` in `src/fec/fec.py` uses `p1 ^ p2` rather than true trellis state transitions.
3. **[P1] Hardcoded Parameters in Synchronization**: `SpectraAnalyzer.analyze_file()` calls `recover_carrier()` with `frequency_offset_hz=0.0` and `phase_offset_degrees=0.0`, and uses hardcoded `samples_per_symbol=8`.
4. **[P1] Scikit-Learn Model Version Warning**: Models pickled with `1.9.0` while runtime environment is `1.7.2`.

---

## 4. SIH26147 Requirement Coverage

- **IQ/WAV Ingestion**: `[VERIFIED]`
- **Sampling Frequency Identification**: `[PARTIAL]` (Metadata derived; default 1 MS/s heuristic when missing)
- **Modulation Identification**: `[VERIFIED]` (ML classifier + DSP features)
- **Demodulation (BPSK, QPSK, FSK, QAM)**: `[VERIFIED]`
- **Interleaving Identification & Deinterleaving**: `[VERIFIED]` (Matrix interleaving)
- **FEC Identification & Decoding**: `[MOCK]` (Convolutional placeholder; RS/LDPC missing)
- **Bit Stream Correlation**: `[VERIFIED]`
- **GUI & Visualization**: `[BROKEN]` (Frontend type discrepancy prevents live backend rendering)
