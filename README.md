# SPECTRA — Automated .IQ and .WAV Signal Intelligence Platform
### SIH 2026 Problem Statement 26147 (National Technical Research Organisation - NTRO)

SPECTRA is a modular, high-performance Signal Intelligence (SIGINT) analysis platform built to ingest, preprocess, demodulate, recover, classify, and explain unknown RF recordings in `.IQ`, `.WAV`, and SigMF formats.

---

## 1. System Architecture Overview

```
SPECTRA/
├── contracts/                  # Shared Pydantic data contracts
│   ├── signal.py               # SignalMetadata schema
│   ├── hypothesis.py           # Hypothesis schema
│   ├── demodulation.py         # DemodResult schema
│   ├── recovery.py             # DecodeResult schema
│   ├── correlation.py          # CorrelationResult schema
│   └── analysis.py             # Master AnalysisResult schema
│
├── modules/                    # Core Technical Domains
│   ├── dsp/                    # Ingestion, preprocessing, detection, spectrum, sync, demod
│   │   ├── io/                 # IQ, WAV, SigMF readers
│   │   ├── preprocessing/      # DC offset, normalization, filtering, resampling
│   │   ├── detection/          # Energy detection & segmentation
│   │   ├── spectrum/           # FFT, Welch PSD, STFT, Constellation, SNR
│   │   ├── parameters/         # Sample rate, bandwidth, symbol rate
│   │   ├── synchronization/    # Frequency offset, carrier phase, symbol timing
│   │   ├── demodulation/       # BPSK, QPSK, BFSK, 16QAM demodulators
│   │   └── pipeline.py         # DSP pipeline orchestrator
│   │
│   ├── recovery/               # Bit recovery, FEC, deinterleaving, correlation
│   │   ├── bit_alignment/      # Frame & word boundary alignment
│   │   ├── interleaving/       # Matrix/block and convolutional deinterleaving
│   │   ├── fec/                # Rate 1/2 Viterbi, Reed-Solomon, LDPC
│   │   ├── correlation/        # Preamble catalog, Barker sync, periodicity
│   │   ├── metrics/            # BER calculations
│   │   └── pipeline.py         # Recovery pipeline orchestrator
│   │
│   ├── intelligence/           # Intelligence reasoning & explainability
│   │   ├── candidates.py       # Candidate hypothesis generation
│   │   ├── scoring.py          # Evidence-weighted scoring
│   │   ├── evidence.py         # Multi-modal evidence fusion
│   │   ├── confidence.py       # Confidence categorization
│   │   ├── explainability.py   # "Why?" observation generator
│   │   └── analyzer.py         # Master SpectraAnalyzer engine
│   │
│   └── ml/                     # Machine learning models & feature extraction
│       ├── generation/         # Synthetic signal & impairments generator
│       ├── features/           # 20D feature extractor (cumulants, spectral)
│       ├── training/           # HistGradientBoosting training routines
│       ├── models/             # Trained models & classifier engine
│       └── pipeline.py         # ML pipeline orchestrator
│
├── backend/                    # FastAPI server & SQLite database
│   ├── main.py                 # Application server entry point
│   ├── api/                    # REST routers (analyze, generate, history, export)
│   ├── database/               # SQLite history database & models
│   ├── services/               # Application service layer
│   └── serializers/            # Request/response serializers
│
├── frontend/                   # React + TypeScript + Tailwind + Recharts UI
│   ├── package.json
│   ├── vite.config.ts
│   └── src/
│       ├── api/                # API client
│       ├── components/         # Reusable UI components
│       ├── pages/              # Dashboard, Analyze, Dataset, History, Model pages
│       ├── charts/             # Time-domain, FFT, Spectrogram, Constellation charts
│       ├── hooks/              # Custom React hooks
│       ├── types/              # TypeScript contract definitions
│       ├── utils/              # UI helper utilities
│       └── App.tsx
│
├── data/                       # Models, datasets & fixtures
│   ├── models/                 # Serialized ML models (.joblib)
│   ├── synthetic/              # Generated demo signals (.iq, .wav, .json)
│   └── fixtures/               # Test fixtures & benchmark inputs
│
├── tests/                      # Automated test suite
│   ├── unit/                   # Unit tests (dsp, recovery, intelligence, ml)
│   ├── integration/            # End-to-end integration tests
│   ├── regression/             # Regression test cases
│   └── e2e/                    # End-to-end system tests
│
└── docs/                       # Project documentation
    ├── TEAM_WORKSPACE.md       # Team workspace & module ownership
    ├── ARCHITECTURE.md         # Architecture specification
    ├── API_CONTRACTS.md        # API contracts
    ├── BENCHMARK.md            # Benchmark report
    ├── DEMO_RUNBOOK.md         # Demonstration runbook
    └── CONTRIBUTING.md         # Contributing guidelines
```

---

## 2. Quick Start & Setup

### Prerequisites
- Python 3.11+
- Node.js 18+

### Running Backend API
```bash
python backend/main.py
```
The FastAPI backend starts at `http://localhost:8000` with interactive API docs at `http://localhost:8000/docs`.

### Running Frontend Dashboard
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## 3. Running Automated Tests

```bash
python -m pytest -v
```
