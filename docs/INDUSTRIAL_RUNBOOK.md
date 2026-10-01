# SPECTRA Industrial Validation Runbook

## Goal
Validate the complete signal-analysis product against known synthetic ground truth before using it on unknown recordings.

## Local setup
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m pytest -q
```

## Backend
```bash
python -m backend.main
```
Open `http://localhost:8000/docs`.

## Frontend
```bash
cd frontend
npm ci
npm run build
npm run dev
```

## Demo checks
Use the Analyze page demo bar and verify each supported waveform renders a spectrum, spectrogram, constellation/timing status, modulation candidates, evidence, and a truthful FEC/interleaver status.

## Ground-truth benchmark
```bash
python -m modules.simulation.benchmark --output data/benchmark.json --cases 20
python -m modules.ml.training.train --samples-per-class 40 --evaluate
```
The benchmark must report parameter error, modulation accuracy, BER and decoder validity. Do not publish model metrics until the held-out test set has been evaluated.

## Unknown-metadata test
Upload a raw IQ file without a sample-rate override. The report must show `Unknown` for absolute sampling frequency and must not substitute a default physical rate. Normalized sample-domain analysis may still proceed.

## Failure/edge cases
Test empty files, truncated IQ pairs, unsupported datatype, WAV mono/stereo, missing SigMF metadata, inconsistent SigMF datatype/sample rate, pure noise, weak signal, clipped signal, multiple bursts, very short bursts, and unsupported modulation. The UI must show a controlled status rather than a fabricated result.

## Deployment
Backend is containerized with the repository Dockerfile. The frontend is a separate static container and should be deployed independently (or served by a platform-native static hosting service). Configure `SPECTRA_CORS_ORIGINS`, upload limits, and data directories through environment variables. Do not commit runtime databases or newly generated datasets.

## Ground-truth transmitter chain

Generate a receiver test signal with explicit Fs, Rs, modulation, FEC, interleaver and channel impairments:

```bash
python -m modules.simulation.benchmark --cases 20 --output data/benchmark.json
```

This simulator is separate from the demo data generator so benchmark ground truth is explicit and machine-comparable. Use it for regression tests; do not treat demo labels as model accuracy.
