# SPECTRA — Complete Technical Source of Truth & Forensic Project Context

> **CRITICAL NOTICE FOR AI AGENTS & DEVELOPERS**:  
> This file is the primary technical source of truth for the **SPECTRA** repository. It reflects the **actual verified codebase** as of September 19, 2026. Do not assume functionality exists unless marked as `[VERIFIED]` or documented with exact code pointers below.

---

## 1. Project Identity

- **Project Name**: SPECTRA
- **Problem Statement**: SIH26147 — Automated Analysis of .IQ and .WAV Files
- **Organization**: National Technical Research Organisation (NTRO)
- **Primary Domain**: Radio Frequency (RF) Signal Intelligence, Electronic Support Measures (ESM), Automated Demodulation & Protocol Analysis.
- **Repository Root**: `c:\Users\Sachi\Desktop\sih\SPECTRA`

---

## 2. Problem Statement (SIH26147)

NTRO requires an automated signal analysis platform capable of:
1. Ingesting raw `.IQ` binary, `.WAV` audio/stereo IQ, and `.sigmf-meta` metadata files without manual intervention.
2. Estimating key signal parameters: sampling frequency, center frequency, occupied bandwidth, signal-to-noise ratio (SNR), and symbol rate.
3. Classifying modulation schemes (BPSK, QPSK, 8PSK, 2FSK, 4FSK, 16QAM, 64QAM, AM, FM) using machine learning and physical DSP validation.
4. Performing carrier synchronization, symbol timing recovery, and demodulation to extract raw bitstreams.
5. Identifying matrix/block interleaving patterns and performing deinterleaving.
6. Identifying Forward Error Correction (FEC) schemes (Convolutional, Reed-Solomon, LDPC) and decoding bitstreams.
7. Correlating bitstreams against standard frame preambles and sync words (Barker 11/13, IEEE 802.15.4, 1010 preamble).
8. Providing an intuitive, high-aesthetic GUI with real-time spectrum, spectrogram, waterfall, and constellation visualizations.
9. Offering explainable AI (XAI) evidence justification ("Why did the system infer this modulation?") and automated analyst PDF reporting.

---

## 3. Current Repository Status

- **Build / Test Suite**: 12 Pytest tests **ALL PASSING** (0 failures, 3 warnings due to Scikit-Learn version mismatch `1.9.0` vs `1.7.2`).
- **Backend**: **OPERATIONAL** (FastAPI + Uvicorn server, SQLite analysis history database).
- **Frontend**: **PRESENT WITH P0 API DISCREPANCY** (React + Vite + Tailwind UI compiled, but API TypeScript client uses mismatched endpoint paths/parameters).
- **DSP Core**: **OPERATIONAL** (IO parsers, preprocessing, 20D feature extraction, FFT/PSD/Spectrogram/Constellation math).
- **ML Core**: **OPERATIONAL** (Trained `HistGradientBoostingClassifier` models for IQ, WAV, and Fused signals; 7/9 classification accuracy on synthetic test bench).

---

## 4. Verified Capabilities `[VERIFIED]`

- `[VERIFIED]` Ingestion of raw IQ (`complex64`, `complex128`, `int16`, `float32`).
- `[VERIFIED]` Ingestion of mono and stereo IQ `.WAV` files.
- `[VERIFIED]` Parsing of SigMF JSON metadata (`.sigmf-meta`) and payload reconstruction.
- `[VERIFIED]` Preprocessing: DC offset removal and peak magnitude normalization.
- `[VERIFIED]` Spectral analysis: Shifted FFT magnitude spectrum, Welch PSD, 2D STFT spectrogram, constellation points.
- `[VERIFIED]` SNR estimation combining M2M4 2nd/4th moments with spectral noise floor calculation.
- `[VERIFIED]` 20D Feature extraction (time statistics, IQ component statistics, instantaneous frequency std, spectral centroid/bandwidth/flatness/entropy, cumulants C40/C42).
- `[VERIFIED]` Multi-modal ML modulation classification (IQ-only, WAV-only, Fused IQ+WAV models).
- `[VERIFIED]` Symbol demodulation slicers for BPSK, QPSK, BFSK, 16QAM.
- `[VERIFIED]` Matrix deinterleaving and autocorrelation periodicity depth search.
- `[VERIFIED]` Frame preamble discovery and cross-correlation matching.
- `[VERIFIED]` Multi-source analyst evidence aggregation and PDF report generation via ReportLab.
- `[VERIFIED]` SQLite analysis history persistence.

---

## 5. Partial Capabilities `[PARTIAL]`

- `[PARTIAL]` **Carrier Frequency & Phase Offset Correction**: Math functions `correct_frequency_offset()` and `correct_phase_offset()` exist in [`src/synchronization/carrier_recovery.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/carrier_recovery.py#L11), but `analyzer.py` calls them with hardcoded `0.0` offsets because automated frequency offset estimation before correction is missing.
- `[PARTIAL]` **Symbol Timing Sync**: `sample_symbols()` in [`src/synchronization/timing_sync.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/synchronization/timing_sync.py#L30) estimates timing phase offset, but uses a hardcoded `samples_per_symbol=8` parameter.
- `[PARTIAL]` **Modulation Demodulation Routing**: Demodulator router in [`src/demodulation/demodulators.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/demodulation/demodulators.py#L70) defaults unhandled modulations (8PSK, 64QAM) to QPSK / 16QAM slicers.
- `[PARTIAL]` **ML Modulation Accuracy**: 7 of 9 classes classify with >85% accuracy, but 4FSK and AM are misclassified as 2FSK.

---

## 6. Missing Capabilities `[MISSING]`

- `[MISSING]` **True Viterbi Trellis Decoder**: [`src/fec/fec.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/fec/fec.py#L21) contains a simplified XOR mock (`p1 ^ p2`) instead of trellis state transitions.
- `[MISSING]` **Reed-Solomon / LDPC Decoders**: No code exists for RS or LDPC decoding.
- `[MISSING]` **Costas Loop**: Code comments claim Costas loop tracking, but no feedback loop is implemented.
- `[MISSING]` **Audio AM/FM Demodulation**: AM/FM modulation is detected by ML, but audio message extraction is not implemented.
- `[MISSING]` **Model Status/Metrics Endpoints**: Backend lacks `/api/model/status` and `/api/model/metrics` endpoints requested by frontend.

---

## 7. Repository Structure

```
SPECTRA/
├── backend/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── analyze.py      # /api/analyze router (Upload, Demo, PDF export)
│   │   ├── generate.py     # /api/generate router (Custom synthetic, Demos list)
│   │   └── history.py      # /api/history router (Fetch sqlite records)
│   ├── database/
│   │   └── database.py     # SQLite history persistence manager
│   └── main.py             # FastAPI application entry point
├── data/
│   ├── models/             # Trained .joblib classifier models
│   └── synthetic/          # Generated demo .iq, .wav, .json files
├── docs/                   # Forensic audit documentation
├── frontend/
│   ├── src/
│   │   ├── charts/         # Time, Freq, Spectrogram, Constellation Plotly charts
│   │   ├── components/     # Navbar, DemoBar
│   │   ├── pages/          # AnalyzePage, DashboardPage, HistoryPage, etc.
│   │   ├── services/       # api.ts (Fetch API client)
│   │   ├── types/          # signal.ts (TypeScript interface definitions)
│   │   ├── App.tsx         # Main UI layout component
│   │   └── main.tsx        # Vite React entry point
│   ├── package.json
│   └── vite.config.ts
├── src/
│   ├── analysis/
│   │   ├── analyzer.py     # Master SpectraAnalyzer pipeline engine
│   │   └── reporting.py    # ReportLab PDF generator
│   ├── contracts/
│   │   └── schemas.py      # Pydantic data contracts (AnalysisResult)
│   ├── correlation/
│   │   └── correlation.py  # Preamble cross-correlation matcher
│   ├── demodulation/
│   │   └── demodulators.py # BPSK, QPSK, BFSK, 16QAM slicers
│   ├── detection/
│   │   └── energy_detection.py # Energy & average power thresholding
│   ├── features/
│   │   └── extractor.py    # 20D feature vector extractor
│   ├── fec/
│   │   └── fec.py          # FEC evaluator & mock Viterbi decoder
│   ├── interleaving/
│   │   └── deinterleaving.py # Matrix deinterleaver & depth search
│   ├── io/
│   │   ├── iq_parser.py    # Raw binary IQ file parser
│   │   ├── wav_parser.py   # WAV audio / stereo IQ file parser
│   │   └── sigmf_parser.py # SigMF metadata JSON parser
│   ├── modulation/
│   │   └── classifier.py   # HistGradientBoostingClassifier engine
│   ├── preprocessing/
│   │   └── preprocessing.py# DC offset removal & peak normalization
│   ├── spectrum/
│   │   └── spectrum.py     # FFT, Welch PSD, STFT, M2M4 SNR engine
│   ├── synchronization/
│   │   ├── carrier_recovery.py # Frequency/Phase rotation math
│   │   └── timing_sync.py   # Symbol timing phase offset search
│   └── data_gen.py         # Synthetic RF signal generator
├── tests/
│   ├── test_dsp.py
│   ├── test_io.py
│   ├── test_pipeline.py
│   └── test_sync_demod.py
├── pyproject.toml
└── README.md
```

---

## 8. Runtime Architecture

```
User File Upload / Demo Request
          │
          ▼
   FastAPI Server (backend/main.py)
          │
          ▼
   SpectraAnalyzer (src/analysis/analyzer.py)
          │
   ┌──────┴────────────────────────────────────────┐
   │ 1. File Parsing (src/io/)                    │
   │ 2. Preprocessing (src/preprocessing/)        │
   │ 3. Spectral DSP & Features (src/spectrum/, src/features/)
   │ 4. ML Modulation Classification (src/modulation/)
   │ 5. Carrier & Symbol Sync (src/synchronization/)
   │ 6. Demodulation Slicing (src/demodulation/)   │
   │ 7. Deinterleaving (src/interleaving/)        │
   │ 8. FEC Evaluation (src/fec/)                  │
   │ 9. Bit Correlation (src/correlation/)        │
   │ 10. Evidence Fusion & Pydantic Assembly      │
   └──────┬────────────────────────────────────────┘
          │
          ├──────────────────────────┐
          ▼                          ▼
SQLite DB History          PDF Report Exporter
(data/analysis_history.db)  (src/analysis/reporting.py)
```

---

## 9. Data Flow

1. Raw byte stream ingested via `parse_iq_file()`, `parse_wav_file()`, or `reconstruct_iq_from_sigmf()`. Output: `np.ndarray` (`complex64`).
2. Signal normalized to unit peak via `normalize_signal(remove_dc_offset(signal))`.
3. Frequency domain features extracted via `analyze_freq_domain()`, `compute_spectrogram()`, `compute_constellation()`, `estimate_snr()`.
4. 20D feature vector generated by `extract_signal_features()`.
5. Feature vector fed into `ModulationClassifierEngine.classify_signal()`. Output: top modulation prediction and confidence percentage.
6. Carrier recovery (`recover_carrier()`) and symbol sampling (`sample_symbols()`) extract symbol array.
7. `demodulate_signal()` converts symbol array to `uint8` bitstream.
8. `detect_interleaver_periodicity()` searches bitstream for matrix interleaving depth; `deinterleave_matrix()` transposes bits.
9. `evaluate_fec_hypothesis()` checks bit error rate under FEC polynomials.
10. `find_preamble()` correlates deinterleaved bits against Barker / 1010 sync words.
11. Evidence items assembled into `AnalysisResult` Pydantic model and returned to FastAPI caller.

---

## 10. Core Contracts

The authoritative master output contract is [`src/contracts/schemas.py:AnalysisResult`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/contracts/schemas.py#L50).

Key fields:
- `id`: `str` (UUIDv4)
- `timestamp`: `str` (ISO-8601 UTC)
- `filename`: `str`
- `metadata`: `SignalMetadata` (`filename`, `file_type`, `file_size_bytes`, `duration_seconds`, `sample_rate`, `center_frequency`, `channels`, `sample_format`)
- `snr_db`: `float`
- `occupied_bandwidth_hz`: `float`
- `estimated_symbol_rate`: `float`
- `modulation_candidates`: `List[Hypothesis]`
- `top_modulation`: `str`
- `modulation_confidence`: `float`
- `synchronization_status`: `Dict[str, Any]`
- `fec_candidate`: `Dict[str, Any]`
- `interleaving_candidate`: `Dict[str, Any]`
- `demodulated_bits_sample`: `List[int]`
- `evidence_breakdown`: `List[Dict[str, Any]]`
- `time_domain`: `Dict[str, Any]`
- `freq_domain`: `Dict[str, Any]`
- `spectrogram`: `Dict[str, Any]`
- `constellation`: `Dict[str, Any]`
- `ground_truth_comparison`: `Optional[Dict[str, Any]]`

---

## 11. Input Formats

- **Raw IQ (`.iq`, `.raw`, `.bin`)**: Supports `datatype="complex64"`, `"complex128"`, `"int16"`, `"float32"`, `"auto"`. Auto-detects based on byte divisibility. Default sample rate: 1.0 MS/s (overridable).
- **WAV Files (`.wav`)**: Uses `scipy.io.wavfile`. Handles 16-bit, 32-bit, and 8-bit PCM. If 2 channels, treats CH1=In-phase, CH2=Quadrature. Sample rate derived from RIFF header.
- **SigMF Metadata (`.sigmf-meta`)**: Parses JSON global and capture blocks. Datatypes mapped via `SIGMF_DTYPE_MAP` (`cf32_le`, `ci16_le`, `cf64_le`, etc.).

---

## 12. Preprocessing

- `remove_dc_offset()`: `samples - np.mean(samples)`. `[VERIFIED]`
- `normalize_signal()`: `samples * (target_peak / max_magnitude)`. `[VERIFIED]`
- `lowpass_filter()`: 5th-order Butterworth low-pass filter using `scipy.signal.sosfilt`. Implemented but not invoked by default pipeline. `[UNTESTED]`
- `resample_signal()`: Polyphase resampling using `scipy.signal.resample_poly`. Implemented but not invoked by default pipeline. `[UNTESTED]`

---

## 13. Signal Detection

- `calculate_signal_power()`: `np.abs(samples)**2`. `[VERIFIED]`
- `detect_energy()`: `power > threshold`. `[VERIFIED]`
- `detect_by_average_power()`: `power > (mean_power * threshold_factor)`. `[VERIFIED]`

---

## 14. Spectral Analysis

- `analyze_freq_domain()`: FFT shift magnitude spectrum in dB + Welch PSD + 3dB bandwidth + 99% occupied bandwidth + spectral centroid + spectral bandwidth + spectral flatness. `[VERIFIED]`
- `compute_spectrogram()`: STFT matrix via `scipy.signal.stft` (nperseg=256). Returns 2D grid of dB values. `[VERIFIED]`
- `compute_constellation()`: Decimates IQ signal to maximum 1500 points for plot rendering. Returns raw and normalized I/Q coordinates. `[VERIFIED]`
- `estimate_snr()`: Combines M2M4 moments ($S = \sqrt{2 M_2^2 - M_4}, N = M_2 - S$) with spectral noise floor median. Formula: `0.6 * snr_m2m4 + 0.4 * snr_spectral`. `[VERIFIED]`

---

## 15. Feature Engineering

Function `extract_signal_features()` in [`src/features/extractor.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/features/extractor.py#L13) extracts a **20-dimensional feature vector**:
1. `mag_mean`: Mean of magnitude
2. `mag_var`: Variance of magnitude
3. `rms`: Root mean square
4. `peak`: Peak magnitude
5. `crest_factor`: Peak / RMS ratio
6. `kurtosis`: Statistical kurtosis of magnitude
7. `skewness`: Statistical skewness of magnitude
8. `i_mean`: Mean of I component
9. `i_var`: Variance of I component
10. `q_mean`: Mean of Q component
11. `q_var`: Variance of Q component
12. `iq_corr`: Pearson correlation coefficient between I and Q
13. `inst_freq_std`: Standard deviation of instantaneous frequency ($\frac{d\phi}{dt}$)
14. `spectral_centroid`: Center of mass of power spectrum
15. `spectral_bw`: Standard deviation of power spectrum around centroid
16. `spectral_flatness`: Ratio of geometric mean to arithmetic mean of PSD
17. `spectral_entropy`: Spectral entropy of normalized PSD
18. `m20_abs`: $|M_{20}| = |\mathbb{E}[z^2]|$
19. `c40`: Cumulant $C_{40} = |M_{40} - 3 M_{20}^2|$
20. `c42`: Cumulant $C_{42} = |M_{42} - |M_{20}|^2 - 2 M_{21}^2|$

---

## 16. Parameter Estimation

- **Sample Rate**: Metadata-derived from SigMF / WAV RIFF header, or user override. Default heuristic = 1.0 MS/s.
- **Center Frequency**: Metadata-derived from SigMF captures block, default = 0.0 Hz.
- **Symbol Rate**: DSP-derived: `sample_rate / 8.0` (based on fixed 8 samples/symbol assumption).
- **Occupied Bandwidth**: DSP-estimated: 99% cumulative spectral power bandwidth from Welch PSD.
- **SNR**: DSP-estimated: Hybrid M2M4 + spectral noise floor method.

---

## 17. Modulation Classification

Engine: `ModulationClassifierEngine` in [`src/modulation/classifier.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/modulation/classifier.py#L18).
- **Supported Classes (9)**: `BPSK`, `QPSK`, `8PSK`, `2FSK`, `4FSK`, `16QAM`, `64QAM`, `AM`, `FM`.
- **Models**: `HistGradientBoostingClassifier` trained on 20D feature vectors.
- **Model Files**: `data/models/iq_classifier.joblib`, `data/models/wav_classifier.joblib`, `data/models/fused_classifier.joblib`.
- **Inference Benchmark**: 7/9 correct on synthetic suite (4FSK and AM misclassify as 2FSK).

---

## 18. Synchronization

- **Carrier Frequency Offset Correction**: `correct_frequency_offset(iq, offset_hz, fs)` rotates samples by $\exp(-j 2\pi f_{off} n / f_s)$. `[VERIFIED]`
- **Carrier Phase Offset Correction**: `correct_phase_offset(iq, phase_deg)` rotates samples by $\exp(-j \phi_{rad})$. `[VERIFIED]`
- **Symbol Timing Offset**: `estimate_timing_offset(iq, sps)` searches offset index ($0 \dots sps-1$) maximizing average energy. `[VERIFIED]`
- **Symbol Sampling**: `sample_symbols(iq, sps, offset)` extracts `iq[offset::sps]`. `[VERIFIED]`

---

## 19. Demodulation

Engine: `demodulate_signal(symbols, modulation)` in [`src/demodulation/demodulators.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/demodulation/demodulators.py#L70).
- `demodulate_bpsk()`: Real $\ge 0 \to 0$, Real $< 0 \to 1$. `[VERIFIED]`
- `demodulate_qpsk()`: Gray mapping: $(+I,+Q)\to 00, (-I,+Q)\to 10, (-I,-Q)\to 11, (+I,-Q)\to 01$. `[VERIFIED]`
- `demodulate_fsk()`: Phase derivative sign ($\frac{d\phi}{dt} \ge 0 \to 0, < 0 \to 1$). `[VERIFIED]`
- `demodulate_16qam()`: 16QAM Gray slicer across 4 amplitude levels ($-3, -1, 1, 3$). `[VERIFIED]`

---

## 20. Interleaving

Engine: [`src/interleaving/deinterleaving.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/interleaving/deinterleaving.py).
- `deinterleave_matrix(bits, rows, cols)`: Transposes bit array reshaped as `(num_blocks, cols, rows)` back to `(num_blocks, rows, cols)`. `[VERIFIED]`
- `detect_interleaver_periodicity(bits)`: Computes bitstream autocorrelation. Dominant lag peak above threshold 0.35 identifies matrix dimensions. `[VERIFIED]`

---

## 21. Forward Error Correction (FEC)

Engine: [`src/fec/fec.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/fec/fec.py).
- `calculate_ber(bits1, bits2)`: Bit error rate comparison. `[VERIFIED]`
- `viterbi_decode_half_rate()`: `[MOCK]` Simplified XOR trace fallback (`p1 ^ p2`).
- `evaluate_fec_hypothesis()`: Evaluates re-encoding BER under $K=7$ polynomial. Returns hypothesis scheme dict. `[VERIFIED]`

---

## 22. Bit Correlation

Engine: [`src/correlation/correlation.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/correlation/correlation.py).
- `correlate_bits(bits, pattern)`: Converts $0/1 \to -1/+1$ and computes normalized `np.correlate`. `[VERIFIED]`
- `find_preamble(bits)`: Scans catalog (`1010_ALT`, `BARKER_11`, `BARKER_13`, `IEEE_802_15_4`). Correlation peak $> 0.75$ triggers detection. `[VERIFIED]`

---

## 23. Intelligence Engine

Engine: `SpectraAnalyzer` in [`src/analysis/analyzer.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/analysis/analyzer.py#L27). Integrates ingestion, preprocessing, spectral analysis, ML classification, carrier sync, symbol sampling, demodulation, deinterleaving, FEC testing, bit correlation, and evidence breakdown into an `AnalysisResult` Pydantic payload. `[VERIFIED]`

---

## 24. Confidence System

Hypothesis confidence rating:
- `HIGH`: ML model confidence $> 75\%$
- `MEDIUM`: ML model confidence $40\% - 75\%$
- `LOW`: ML model confidence $< 40\%$

---

## 25. Explainability

Multi-source evidence breakdown output by `analyzer.py`:
- `constellation`: Constellation scatter observation & strength
- `spectral_psd`: Occupied bandwidth observation
- `snr_estimator`: M2M4 SNR estimate observation
- `interleaving_autocorr`: Autocorrelation lag depth observation
- `fec_evaluator`: Re-encoding BER observation
- `bit_correlation`: Preamble sync word detection observation

---

## 26. Synthetic Data Generator

Module: [`src/data_gen.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/data_gen.py).
- `generate_synthetic_rf_signal()`: Generates synthetic IQ signals for all 9 modulations with configurable SNR, FEC, interleaving, frequency offset, and phase offset.
- `save_synthetic_dataset()`: Populates `data/synthetic/` with 9 default demo signals (`.iq`, `.wav`, `.json`).

---

## 27. ML Models

Directory: [`data/models/`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/data/models).
- `iq_classifier.joblib` (1.19 MB)
- `wav_classifier.joblib` (1.24 MB)
- `fused_classifier.joblib` (1.23 MB)

---

## 28. Backend

FastAPI Application in [`backend/main.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/backend/main.py#L16).
- CORS Middleware enabled (`allow_origins=["*"]`).
- Auto-initializes SQLite database and populates synthetic dataset on startup.

---

## 29. API Reference

- `POST /api/analyze`: Upload file analysis.
- `GET /api/analyze/demo/{demo_id}`: Run demo signal analysis.
- `POST /api/analyze/export-pdf`: Export PDF report buffer.
- `POST /api/generate`: Generate custom synthetic signal payload.
- `GET /api/generate/demos`: List available demo signals.
- `GET /api/history`: Fetch historical analysis runs.
- `GET /api/history/{record_id}`: Fetch detailed analysis record by ID.

---

## 30. Database

SQLite Database located at `data/analysis_history.db`.  
Table `history`: `id`, `timestamp`, `filename`, `format`, `sample_rate`, `modulation`, `confidence`, `fec_scheme`, `interleaving`, `snr_db`, `processing_time_ms`, `report_json`. `[VERIFIED]`

---

## 31. Frontend

React 18 + TypeScript + Vite application in `frontend/`.
- UI pages: `DashboardPage`, `AnalyzePage`, `HistoryPage`, `DatasetPage`, `ModelInfoPage`, `AboutPage`.
- UI components: `Navbar`, `DemoBar`.

---

## 32. Visualization

Interactive Plotly charts in `frontend/src/charts/`:
- `TimeDomainChart.tsx`: I/Q time-domain waveform
- `FreqSpectrumChart.tsx`: FFT & Welch PSD magnitude spectrum
- `SpectrogramChart.tsx`: 2D STFT Spectrogram heatmap
- `ConstellationChart.tsx`: I/Q scatter plot

---

## 33. Reporting

Module [`src/analysis/reporting.py`](file:///c:/Users/Sachi/Desktop/sih/SPECTRA/src/analysis/reporting.py#L16) compiles PDF reports using ReportLab (`SimpleDocTemplate`). Generates structured tables and bulleted evidence checklists.

---

## 34. Testing

Pytest suite in `tests/`:
- 12 unit tests verifying DSP, IO, pipeline, carrier recovery, QPSK demodulation, deinterleaving, and preamble searching. Run via `python -m pytest -v`. `[VERIFIED]`

---

## 35. Performance

- **End-to-End Analysis Latency**: ~1.55 seconds for 16,384 samples complex64 file on Intel CPU.
- **Memory Usage**: Minimal (<150 MB RSS for python backend).

---

## 36. Security Audit Summary

- CORS allowed to `*`.
- Joblib unpickling models without hash verification.
- Unbounded file upload buffer read.

---

## 37. Known Bugs

1. **P0 API Schema Mismatch**: Frontend expects different field names (`modulation_prediction`) than backend (`top_modulation`).
2. **P0 PDF Export Endpoint mismatch**: Frontend calls `/api/export/pdf`, backend routes `/api/analyze/export-pdf`.
3. **P1 Mock Viterbi Decoder**: `viterbi_decode_half_rate` is an XOR fallback.
4. **P1 Hardcoded Sync Parameters**: Frequency offset hardcoded to 0 in `analyzer.py`.

---

## 38. Technical Debt

- React frontend branding aligned to SPECTRA across all views.
- Unused functions (`lowpass_filter`, `resample_signal`) in `preprocessing.py`.
- Hardcoded `sps=8` in timing synchronization.

---

## 39. SIH26147 Requirement Matrix

| Requirement | SPECTRA Implementation | Evidence / Status |
|---|---|---|
| IQ/WAV Ingestion | `iq_parser.py`, `wav_parser.py`, `sigmf_parser.py` | `[VERIFIED]` |
| Sample Rate Identification | Metadata header / User override / 1 MS/s default | `[PARTIAL]` |
| Modulation Classification | `classifier.py` 20D feature ML | `[VERIFIED]` |
| BPSK, QPSK, BFSK, 16QAM Demodulation | `demodulators.py` | `[VERIFIED]` |
| Matrix Deinterleaving | `deinterleaving.py` | `[VERIFIED]` |
| Convolutional FEC Decoding | `fec.py` | `[MOCK]` |
| Reed-Solomon / LDPC Decoding | None | `[MISSING]` |
| Bit Stream Preamble Correlation | `correlation.py` | `[VERIFIED]` |
| GUI & Charts | `frontend/src/` Plotly components | `[BROKEN]` (API mismatch) |

---

## 40. Team Ownership Matrix

- **SRIKAR**: DSP / RF Engine (`preprocessing.py`, `spectrum.py`, `carrier_recovery.py`, `timing_sync.py`).
- **ADI**: Communications & FEC (`demodulators.py`, `deinterleaving.py`, `fec.py`, `correlation.py`).
- **JAY SIMHA**: Analysis & Intelligence (`analyzer.py`, `reporting.py`, `schemas.py`).
- **SHABISTA**: ML & Data (`extractor.py`, `classifier.py`, `data_gen.py`, `data/models/`).
- **LAHARI**: Backend (`backend/main.py`, `backend/api/`, `backend/database/`).
- **SACHIN**: Frontend (`frontend/src/`).

---

## 41. Development Rules

1. Never commit modified implementation without running `python -m pytest -v`.
2. Do not introduce breaking schema changes to `src/contracts/schemas.py` without updating frontend TypeScript interfaces in `frontend/src/types/signal.ts`.
3. Preserve existing docstrings and license headers (`MIT / Permissive`).

---

## 42. Integration Rules

1. All new DSP algorithms must be wrapped in `src/` modules before being called by `SpectraAnalyzer`.
2. FastAPI endpoints must validate input files before passing bytes to `SpectraAnalyzer`.

---

## 43. What NOT to Change

- Do not alter the 20D feature vector layout in `src/features/extractor.py` without retraining all `.joblib` models in `data/models/`.
- Do not delete sample signals in `data/synthetic/`.
- Do not modify unit test expectations in `tests/`.

---

## 44. Recommended Next Technical Work

1. **Fix API Discrepancy (P0)**: Update `frontend/src/services/api.ts` to map backend `AnalysisResult` fields cleanly to UI state.
2. **Implement True Viterbi Decoder (P1)**: Replace XOR placeholder in `src/fec/fec.py` with standard Viterbi trellis decoding algorithm.
3. **Automate Frequency Offset Estimation (P1)**: Add FFT peak carrier frequency offset estimation prior to `recover_carrier()`.
4. **Re-train ML Models (P1)**: Train models with scikit-learn 1.7.2 to fix unpickling warnings and resolve 4FSK/AM misclassifications.

---

## 45. Complete Capability Summary

| Area | Status Tag | Verified Real-World Behavior |
|---|---|---|
| IQ Parsing | `[VERIFIED]` | Parses complex64, complex128, int16, float32 raw IQ buffers. |
| WAV Parsing | `[VERIFIED]` | Parses 16-bit, 32-bit, 8-bit PCM mono audio and stereo IQ WAV files. |
| SigMF Parsing | `[VERIFIED]` | Extracts metadata JSON and reconstructs binary IQ payloads. |
| Preprocessing | `[VERIFIED]` | DC offset removal and peak normalization operational. |
| Spectral Engine | `[VERIFIED]` | FFT, Welch PSD, STFT Spectrogram, Constellation, and M2M4 SNR operational. |
| 20D Features | `[VERIFIED]` | Extract time stats, IQ stats, spectral stats, and C40/C42 cumulants. |
| Modulation ML | `[VERIFIED]` | HistGradientBoostingClassifier models active (7/9 accurate). |
| Carrier Sync | `[PARTIAL]` | Phase/freq offset rotation implemented; automated estimation & Costas missing. |
| Demodulation | `[VERIFIED]` | BPSK, QPSK, BFSK, 16QAM symbol slicers functional. |
| Deinterleaving | `[VERIFIED]` | Row-write / column-read matrix transposition and autocorrelation lag search. |
| FEC | `[MOCK]` | Rate 1/2 Viterbi decoder is a mock XOR fallback (`p1 ^ p2`). |
| Bit Correlation | `[VERIFIED]` | Preamble cross-correlation matcher active. |
| Intelligence Pipeline | `[VERIFIED]` | Master `SpectraAnalyzer` orchestrator active. |
| FastAPI Backend | `[VERIFIED]` | Upload, Demo, History, Export PDF endpoints active. |
| SQLite Database | `[VERIFIED]` | Persists analysis runs in `data/analysis_history.db`. |
| React Frontend | `[BROKEN]` | UI built, but API client path/type mismatch breaks live upload rendering. |
