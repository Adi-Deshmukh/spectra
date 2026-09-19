# SPECTRA — Automated .IQ & .WAV Signal Intelligence Platform

**Smart India Hackathon 2026 (SIH26147)**  
**Organization:** National Technical Research Organisation (NTRO)  
**Category:** Software | **Theme:** Space Technology  

---

## 1. Project Overview

**SPECTRA** is an end-to-end, production-grade RF signal intelligence system designed to ingest raw `.iq` complex binary recordings, `.wav` audio/IQ recordings, and GNU Radio `.sigmf` metadata files. It executes digital signal processing (DSP) preprocessing, spectral analysis, feature extraction, symbol synchronization, modulation classification (combining ML candidate proposals with physical DSP evidence verification), deinterleaving, Forward Error Correction (FEC) decoding, preamble correlation, and presents analyst-ready insights through an interactive React dashboard.

> *"From raw complex signal recordings to explainable signal intelligence profiles."*

---

## 2. Key Architecture & Features

- **Multi-Format Input Engine**: Standalone `.iq` (`complex64`, `complex128`, `int16`, `float32`), `.wav` (stereo IQ or mono audio), and GNU Radio `.sigmf` metadata.
- **Explainable AI & Physical Verification**: ML models propose candidates, while DSP constellation clustering, phase statistics, and BER checks physically verify candidate schemes. Insufficient evidence yields `"UNKNOWN"` with `"LOW"` confidence.
- **DSP Visualization Suite**: Interactive Plotly charts for Time-Domain Waveforms, Welch PSD & FFT Spectrum, STFT Spectrogram Heatmap, and I vs Q Constellation Diagrams.
- **Carrier & Symbol Synchronization**: Costas loop frequency/phase recovery and Gardner / Mueller & Müller symbol clock timing recovery.
- **Demodulation & FEC Recovery**: Symbol slicers for BPSK, QPSK, BFSK, 16QAM, matrix deinterleaving, Viterbi decoding, and preamble correlation.
- **Analyst PDF & JSON Exporter**: ReportLab PDF generator and structured JSON exporter.
- **SIH Presentation Demo Mode**: 1-click execution on pre-generated test signals (`QPSK`, `BPSK`, `16QAM`, `2FSK`, `4FSK`, `8PSK`, `64QAM`, `AM`, `FM`).

---

## 3. Team Ownership Structure

| Team Member | Module Responsibility | Domain |
|---|---|---|
| **SRIKAR** | `src/io/`, `src/preprocessing/`, `src/spectrum/`, `src/detection/`, `src/parameter_estimation/`, `src/synchronization/` | DSP / RF / Receiver |
| **ADI** | `src/interleaving/`, `src/fec/`, `src/correlation/` | Communications / Signal Recovery |
| **JAY SIMHA** | `src/analysis/`, `src/reporting/` | Analysis / Intelligence / Explainability |
| **SHABISTA** | `src/modulation/`, `data/synthetic/`, `data/models/` | ML / Data Generation |
| **LAHARI** | `backend/` (`main.py`, routers, SQLite history) | Backend / Integration |
| **SACHIN** | `frontend/` (React 18 + Vite + Plotly + Tailwind) | Frontend / UI & Visualization |

---

## 4. Quick Start & Setup

### Prerequisites
- Python 3.11+
- Node.js v18+ & npm

### Running Backend API
```bash
# Navigate to SPECTRA root
cd SPECTRA

# Run FastAPI Server (Port 8000)
python -m backend.main
```

### Running Frontend Dashboard
```bash
# Navigate to frontend
cd SPECTRA/frontend

# Install dependencies & run Vite server
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## 5. Running Automated Tests

```bash
cd SPECTRA
python -m pytest tests/
```

---

## 6. Project Directory Structure

```
SPECTRA/
├── backend/
│   ├── api/                  # REST endpoints (/analyze, /generate, /history)
│   ├── database/             # SQLite analysis history
│   └── main.py               # FastAPI server entry point
├── frontend/                 # React 18 + Vite + Plotly UI
├── src/                      # Core Signal Engine
│   ├── io/                   # IQ, WAV, SigMF parsers
│   ├── preprocessing/        # DC removal, normalization, filtering, resampling
│   ├── detection/            # Energy detection & burst segmentation
│   ├── spectrum/             # FFT, Welch PSD, STFT Spectrogram, Constellation, SNR
│   ├── features/             # 20D cumulants (C40, C42), spectral stats
│   ├── parameter_estimation/ # Bandwidth, symbol rate estimation
│   ├── modulation/           # ML classifier + DSP physical verification
│   ├── synchronization/      # Costas loop & symbol timing recovery
│   ├── demodulation/         # BPSK, QPSK, BFSK, 16QAM symbol slicers
│   ├── interleaving/         # Matrix deinterleaver & autocorrelation periodicity
│   ├── fec/                  # Viterbi decoder & BER estimation
│   ├── correlation/          # Preamble correlation & sync word search
│   ├── analysis/             # Intelligence engine, evidence fusion, PDF exporter
│   ├── contracts/            # Pydantic data schemas
│   └── data_gen.py           # Synthetic dataset generator
├── data/
│   ├── models/               # Joblib ML classifiers
│   └── synthetic/            # Pre-generated demo signal files & ground truths
├── tests/                    # Pytest test suite
└── docs/                     # Architecture & Audit documentation
```
