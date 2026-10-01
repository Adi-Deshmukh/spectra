# SPECTRA — Signal Intelligence & Recovery Platform

SPECTRA is an automated analysis and recovery platform for recorded .IQ, .WAV and SigMF data. It follows a coarse-to-fine receiver architecture: deterministic DSP reduces the problem, ML proposes plausible modulation candidates, adaptive hypothesis pruning limits compute, and downstream synchronization/FEC/frame validation provides evidence before a result is accepted.

## What SPECTRA does

Input waveform
→ metadata/provenance
→ signal detection
→ bandwidth/SNR/frequency characterization
→ symbol-rate/timing estimation
→ matched filtering and timing recovery
→ carrier/phase recovery
→ modulation candidates
→ demodulation
→ bit/frame alignment
→ interleaver candidates
→ FEC candidates
→ decoder validation
→ header/payload correlation
→ final recovery

The NTRO/SIH 26147 requirements include parameter identification, FSK/QAM/PSK demodulation, Block/Convolutional/Diagonal/Pseudo-Random de-interleaving, convolutional/Viterbi, Reed-Solomon, concatenated and LDPC FEC, and bitstream correlation for header/payload identification.

## Architecture

The repository is split into:
- modules/dsp: file parsing, preprocessing, detection, spectral analysis, synchronization and demodulation
- modules/recovery: bit alignment, interleaving, FEC, correlation and recovery
- modules/ml: synthetic signal generation, feature extraction, training and classification
- modules/intelligence: evidence fusion, candidate management and analysis orchestration
- backend: FastAPI API and SQLite history
- frontend: React/Vite/Tailwind analyst dashboard
- docs: architecture, validation and deployment runbooks

See docs/INDUSTRIAL_ARCHITECTURE.md for the full engineering architecture and docs/INDUSTRIAL_RUNBOOK.md for exact test commands.

## Design rules

1. Never invent physical metadata. Raw IQ without an absolute timing reference must report sample rate as unknown.
2. Use ML as a candidate proposer, not as the sole authority.
3. Use cheap tests before expensive decoders.
4. Keep multiple hypotheses only when the evidence is ambiguous.
5. Accept a FEC/interleaver result only when downstream validation supports it.
6. Report unknown/unsupported rather than fabricating an interpretation.

## Local development

### Backend

Python 3.11+ is recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m backend.main
```

API: http://localhost:8000  
Health: http://localhost:8000/healthz  
OpenAPI: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm ci
npm run build
npm run dev
```

The API URL is configurable with VITE_API_BASE_URL.

## Tests

Run the complete Python suite:

```bash
python -m pytest -q
```

Run focused industrial pipeline tests:

```bash
python -m pytest -q tests/unit/test_industrial_pipeline.py
```

Build the frontend:

```bash
cd frontend
npm run build
```

Run a production-like stack:

```bash
docker compose up --build
```

## Model training and honest metrics

Training is explicit; startup does not retrain models.

```bash
python -m modules.ml.training.train --samples-per-class 40 --evaluate
```

Measured metrics are written to data/models/metrics.json and exposed by /api/model/metrics. The UI shows N/A until a real held-out evaluation exists.

## Deployment

Backend container:
```bash
docker build -t spectra-backend .
```

Frontend container:
```bash
docker build --build-arg VITE_API_BASE_URL=http://backend:8000 -t spectra-frontend -f frontend/Dockerfile .
```

Recommended production settings:
- set SPECTRA_CORS_ORIGINS to the real frontend origin;
- set SPECTRA_MAX_UPLOAD_MB to an appropriate operational limit;
- keep SPECTRA_GENERATE_DEMOS=0;
- persist /app/data if analysis history is required;
- do not run model training during an API request.

## Current support boundary

SPECTRA is designed to fail honestly on signals that do not provide enough evidence. Universal blind decoding of arbitrary undocumented protocols is not guaranteed. Decoder profiles are required when a coding family needs parameters that cannot be inferred safely from the recording alone.

## Validation philosophy

The primary benchmark is a hidden-ground-truth synthetic corpus plus real recordings. Each generated waveform should have known Fs, symbol rate, modulation, FEC, interleaver and channel impairments. The measured result must be compared against that ground truth at every stage.

This prevents demo metrics, classifier scores or visually plausible plots from being mistaken for validated recovery performance.
