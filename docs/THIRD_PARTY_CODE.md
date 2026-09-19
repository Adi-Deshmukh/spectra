# SPECTRA — Module Architecture & Component Inventory

**Project:** SPECTRA — Automated Analysis of .IQ and .WAV Files  
**Organization:** National Technical Research Organisation (NTRO)  
**Problem Statement:** SIH26147  
**Date:** September 19, 2026  

This document tracks all core subsystems and module components integrated into `SPECTRA`.

| Component | Target SPECTRA Module | Subsystem / Responsibility | License | Attribution |
|---|---|---|---|---|
| **IQ File Parser** | `src/io/iq_parser.py` | Raw binary complex IQ data ingestion | MIT / Permissive | SPECTRA Core |
| **WAV File Parser** | `src/io/wav_parser.py` | Stereo IQ & mono WAV recording ingestion | MIT / Permissive | SPECTRA Core |
| **SigMF Parser** | `src/io/sigmf_parser.py` | SigMF JSON metadata payload parser | MIT / Permissive | SPECTRA Core |
| **FastAPI App Shell** | `backend/main.py` | FastAPI application server & routing | MIT / Permissive | SPECTRA Core |
| **Scikit ML Classifiers**| `data/models/*.joblib` | Multi-modal modulation classifiers | MIT / Permissive | SPECTRA Core |
| **React Dashboard UI** | `frontend/src/*` | Web dashboard & Plotly visualizations | MIT / Permissive | SPECTRA Core |
| **Carrier Synchronization** | `src/synchronization/carrier_recovery.py` | Frequency/phase offset rotation math | MIT / Permissive | SPECTRA Core |
| **Timing Recovery** | `src/synchronization/timing_sync.py` | Symbol timing phase offset search | MIT / Permissive | SPECTRA Core |
| **Symbol Slicers** | `src/demodulation/demodulators.py` | BPSK, QPSK, BFSK, 16QAM slicers | MIT / Permissive | SPECTRA Core |
| **Matrix Deinterleaver**| `src/interleaving/deinterleaving.py` | Row-write/column-read deinterleaving | MIT / Permissive | SPECTRA Core |
| **Viterbi Decoder** | `src/fec/fec.py` | Hard-decision convolutional decoder | MIT / Permissive | SPECTRA Core |
| **Evidence Fusion** | `src/analysis/analyzer.py` | Multi-source analyst evidence engine | MIT / Permissive | SPECTRA Core |
