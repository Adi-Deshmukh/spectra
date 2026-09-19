# SPECTRA — Actual Capability Matrix

This document provides a fine-grained, forensic status audit of every requirement and feature in SPECTRA for SIH26147 (NTRO).

---

## 1. Data Ingestion Capabilities

| Format / Feature | Status | Implementation File | Verification & Behavior Notes |
|---|---|---|---|
| Raw IQ (`complex64`) | `[VERIFIED]` | [iq_parser.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/iq_parser.py#L33) | Correctly parsed via `np.frombuffer(dtype=np.complex64)`. |
| Raw IQ (`complex128`) | `[VERIFIED]` | [iq_parser.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/iq_parser.py#L35) | Casts to `complex64`. Tested in unit tests. |
| Raw IQ (`int16` interleaved) | `[VERIFIED]` | [iq_parser.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/iq_parser.py#L37) | Deinterleaves even/odd indices, divides by 32768.0. Tested. |
| Raw IQ (`float32` interleaved) | `[VERIFIED]` | [iq_parser.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/iq_parser.py#L44) | Deinterleaves even/odd indices. Functional. |
| Mono WAV | `[VERIFIED]` | [wav_parser.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/wav_parser.py#L44) | Converts real signal to `real + 0j` complex array. |
| Stereo WAV (Stereo IQ) | `[VERIFIED]` | [wav_parser.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/wav_parser.py#L40) | Channel 0 = In-phase (I), Channel 1 = Quadrature (Q). |
| SigMF Metadata Parsing | `[VERIFIED]` | [sigmf_parser.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/sigmf_parser.py#L25) | Parses JSON global section & capture frequencies. |
| SigMF Payload Reconstruction | `[VERIFIED]` | [sigmf_parser.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/io/sigmf_parser.py#L46) | Reconstructs IQ from `cf32_le`, `ci16_le`, `cf64_le`, etc. |

---

## 2. Preprocessing & Spectral DSP Capabilities

| Capability | Status | Implementation File | Behavior Notes |
|---|---|---|---|
| DC Offset Removal | `[VERIFIED]` | [preprocessing.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/preprocessing/preprocessing.py#L11) | Subtracts mean of signal. Called in pipeline. |
| Peak Normalization | `[VERIFIED]` | [preprocessing.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/preprocessing/preprocessing.py#L19) | Scales max magnitude to target (1.0). Called in pipeline. |
| Lowpass Filter | `[UNTESTED]` | [preprocessing.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/preprocessing/preprocessing.py#L29) | Butterworth SOS filter implemented, but **NOT called by `analyzer.py`**. |
| Polyphase Resampler | `[UNTESTED]` | [preprocessing.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/preprocessing/preprocessing.py#L51) | Resample poly implemented, but **NOT called by `analyzer.py`**. |
| FFT Power Spectrum | `[VERIFIED]` | [spectrum.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/spectrum/spectrum.py#L22) | `fftshift` magnitude spectrum in dB. |
| Welch PSD | `[VERIFIED]` | [spectrum.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/spectrum/spectrum.py#L27) | `scipy.signal.welch` power spectral density. |
| STFT Spectrogram | `[VERIFIED]` | [spectrum.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/spectrum/spectrum.py#L84) | Computes 2D STFT matrix, downsamples for charts. |
| Constellation Points | `[VERIFIED]` | [spectrum.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/spectrum/spectrum.py#L108) | Raw & normalized IQ scatter points. |
| M2M4 SNR Estimation | `[VERIFIED]` | [spectrum.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/spectrum/spectrum.py#L124) | Combines M2M4 2nd/4th moments with spectral noise floor median. |
| 20D Feature Extraction | `[VERIFIED]` | [extractor.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/features/extractor.py#L13) | Computes time stats, IQ stats, inst freq std, spectral stats, C40, C42. |

---

## 3. Modulation & Demodulation Capabilities

| Modulation Type | ML Classifier Status | Demodulator Status | Call Graph Integration |
|---|---|---|---|
| BPSK | `[VERIFIED]` (100% accuracy) | `[VERIFIED]` (Real slicer) | Fully connected in `analyzer.py` |
| QPSK | `[VERIFIED]` (98.5% accuracy) | `[VERIFIED]` (Gray slicer) | Fully connected in `analyzer.py` |
| 8PSK | `[VERIFIED]` (85.6% accuracy) | `[PARTIAL]` (Falls back to QPSK) | ML runs, demod defaults to QPSK |
| 2FSK | `[VERIFIED]` (66-99% accuracy) | `[VERIFIED]` (Phase derivative) | Fully connected in `analyzer.py` |
| 4FSK | `[PARTIAL]` (Misclassifies as 2FSK) | `[PARTIAL]` (Falls back to BFSK) | ML returns 2FSK |
| 16QAM | `[VERIFIED]` (99.2% accuracy) | `[VERIFIED]` (16QAM Gray slicer) | Fully connected in `analyzer.py` |
| 64QAM | `[VERIFIED]` (100% accuracy) | `[PARTIAL]` (Falls back to 16QAM) | ML returns 64QAM, demod router maps to 16QAM |
| AM | `[PARTIAL]` (Misclassifies as 2FSK) | `[MISSING]` | Audio demodulation not implemented |
| FM | `[VERIFIED]` (100% accuracy) | `[MISSING]` | Audio demodulation not implemented |

---

## 4. Synchronization, Deinterleaving, FEC & Correlation

| Feature | Status | Code Location | Reality / Limitation |
|---|---|---|---|
| Frequency Offset Correction | `[VERIFIED]` | [carrier_recovery.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/carrier_recovery.py#L11) | Math is correct (`exp(-1j * 2pi * f * n / fs)`), but offset passed is hardcoded `0.0`. |
| Phase Offset Correction | `[VERIFIED]` | [carrier_recovery.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/carrier_recovery.py#L19) | Math is correct (`exp(-1j * phase)`), but phase passed is hardcoded `0.0`. |
| Costas Loop | `[MISSING]` | None | README/comments claim Costas loop, but code only does static exponent multiplication. |
| Symbol Timing Offset Estimation | `[VERIFIED]` | [timing_sync.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/timing_sync.py#L11) | Max-energy offset search over `samples_per_symbol`. |
| Symbol Sampling | `[VERIFIED]` | [timing_sync.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/timing_sync.py#L30) | Decimates signal by `samples_per_symbol` (hardcoded to 8). |
| Matrix Deinterleaving | `[VERIFIED]` | [deinterleaving.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/interleaving/deinterleaving.py#L11) | Row-write, column-read block transposition. |
| Interleaver Depth Detection | `[VERIFIED]` | [deinterleaving.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/interleaving/deinterleaving.py#L26) | Autocorrelation peak lag detection for square matrix depth. |
| Hard-Decision Viterbi Decoder | `[MOCK]` | [fec.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/fec/fec.py#L21) | Simplified XOR trace fallback (`p1 ^ p2`). |
| Reed-Solomon Decoder | `[MISSING]` | None | Mentioned in UI / synthetic generator metadata, but no decoder exists. |
| LDPC Decoder | `[MISSING]` | None | Mentioned in UI / synthetic generator metadata, but no decoder exists. |
| Preamble Frame Sync | `[VERIFIED]` | [correlation.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/correlation/correlation.py#L32) | Scans bit stream for Barker (11, 13), 1010, and IEEE 802.15.4 headers. |

---

## 5. Intelligence Engine & Reporting

| Feature | Status | Implementation File | Reality / Limitation |
|---|---|---|---|
| Master Orchestrator | `[VERIFIED]` | [analyzer.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/analysis/analyzer.py#L31) | Synchronous linear pipeline execution. |
| Multi-Source Evidence Fusion | `[VERIFIED]` | [analyzer.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/analysis/analyzer.py#L98) | Aggregates constellation, spectral, SNR, interleaving, FEC, preamble correlation. |
| PDF Report Generation | `[VERIFIED]` | [reporting.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/analysis/reporting.py#L16) | Uses ReportLab to compile PDF document buffer. |
| History Storage | `[VERIFIED]` | [database.py](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/database/database.py#L40) | Stores JSON report and metadata in SQLite (`data/analysis_history.db`). |
