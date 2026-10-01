# SPECTRA — Industrial Signal Analysis Architecture

## Mission

SPECTRA ingests unknown .IQ, .WAV, and SigMF recordings and progressively converts waveform observations into an evidence-backed interpretation and, where supported, recovered information.

Core principle: fast deterministic DSP narrows the problem; ML proposes candidates where classification is ambiguous; downstream synchronization, demodulation, FEC, framing and validation decide which hypothesis survives.

## End-to-end flow

INPUT
  ↓
File parser + metadata provenance
  ↓
Signal detection / segmentation
  ↓
Channelization, filtering, decimation
  ↓
Bandwidth + SNR + frequency characterization
  ↓
Analog-vs-digital routing
  ↓
Symbol-rate candidates (digital)
  ↓
Matched filtering
  ↓
Timing recovery
  ↓
Carrier / phase recovery
  ↓
Modulation candidates
  ↓
Adaptive pruning
  ↓
Soft demodulation
  ↓
Bit / frame alignment
  ↓
Bounded interleaver hypotheses
  ↓
FEC hypotheses
  ↓
Parity / syndrome / CRC / frame validation
  ↓
Header + payload identification
  ↓
Final recovery

## Why it is efficient

The system uses a cheap-to-expensive execution model. PSD, power detection and simple parameter measurements run before symbol synchronization, candidate demodulation and FEC. Wideband signals are reduced to relevant regions/channels before expensive work. Hypothesis expansion is bounded and adaptive; a strong early result can collapse to one candidate, while ambiguity keeps only a small beam of alternatives.

## Sampling-rate provenance

Sampling rate is classified as known, estimated, inferred, or unknown. A raw IQ file without timing metadata must never be presented as having an accurately recovered absolute sample rate merely because a default value is convenient.

## Signal detection

The first signal detector is deterministic short-time energy detection. It estimates a robust noise floor using median/MAD statistics, finds windows with excess power, merges nearby windows and returns bounded signal regions with confidence.

ML is not required for basic signal detection. An optional learned detector can be introduced for dense, overlapping or spectrally unusual captures once deterministic detection is stable.

## Channelization

After a signal region/frequency band is identified, isolate it, filter it and decimate it. This reduces downstream sample volume and therefore synchronization, classification and FEC CPU cost.

## Parameter estimation

Estimate occupied bandwidth, dominant/offset frequency, SNR, spectral shape and duration. These are evidence inputs rather than final semantic labels.

## Digital synchronization

For digital waveforms: estimate samples-per-symbol candidates; use a matched filter where a pulse-shaping model is justified; recover symbol timing with an adaptive timing loop; recover carrier frequency and phase; only then perform high-confidence modulation classification and demodulation.

The repository contains a self-contained matched-filter and Gardner-style timing recovery implementation, while a future GNU Radio backend may be used for higher-throughput production deployments.

## Modulation intelligence

The classifier is a candidate proposer, not the sole authority. Candidate evidence can include classifier probability, constellation geometry, constant-envelope behavior, instantaneous-frequency variation, higher-order statistics, timing consistency and physical bandwidth consistency.

Candidates are adaptively pruned. Strongly separated classifications can continue with one candidate; ambiguous classifications keep a small number.

## Bit recovery

Demodulators should retain soft information whenever possible. The recovery layer explores bit offset, polarity/inversion, byte/word alignment, frame synchronization and bounded interleaver families.

## FEC

Required families are represented explicitly: convolutional/Viterbi, Reed-Solomon, LDPC and concatenated code composition.

Blind FEC identification is inherently configuration-dependent. The system therefore reports profile required when a decoder cannot be meaningfully instantiated from evidence alone. No decoder output is considered proof until independent validation succeeds.

## Validation model

A candidate gains evidence from independent downstream checks: valid decoder state/convergence, low re-encoding residual, RS codeword success, LDPC syndrome validity, frame structure, preamble correlation, CRC/parity and payload consistency.

## Final recovery

For analog AM/FM, the system can reconstruct normalized PCM audio and expose a WAV playback path when an absolute sample rate is known.

For digital data, the system returns recovered bits and frame/payload evidence. Generic arbitrary digital payloads cannot be guaranteed to be audio without an identified payload format or codec.

## AI placement

AI is optional for deterministic DSP. Recommended roles are modulation candidate proposal, signal-family classification, prioritization of hypothesis search and future learned signal detection for difficult recordings.

Do not use an LLM or generic AI model to replace FFTs, filters, timing loops, Viterbi/RS/LDPC or CRC checks.

## Failure states

Malformed or truncated input → controlled validation error.
Unknown sample rate → normalized/sample-domain output; absolute time/frequency marked unknown.
Weak signal → low-confidence or no-lock result.
Ambiguous modulation → keep candidate beam.
Unsupported modulation → no silent fallback.
Missing FEC profile → report profile required.
No valid frame/CRC → do not fabricate payload.

## Testing strategy

Every important algorithm is validated in two modes.

Unit validation uses small mathematical ground-truth cases for IQ decoding, filtering, PSD, timing, demodulators, Viterbi round trips, RS, LDPC and interleaver permutations.

End-to-end ground-truth validation generates signals with known Fs, Rs, modulation, FEC, interleaver, SNR, CFO, phase and timing, then gives only the noisy waveform to SPECTRA and compares inferred outputs against the hidden ground truth.

Required metrics include modulation accuracy, parameter error distributions, detection precision/recall, BER before/after FEC, decoder success rate, frame/header detection, latency, throughput and robustness versus SNR, frequency offset, timing offset, fading and clipping.

## Operational deployment

The backend is packaged as a Python container with a health endpoint and non-root runtime. The frontend is built independently and served as a static SPA through Nginx. Configuration is environment-driven for API URL, CORS and upload limits.

Repository operational files include Dockerfile, frontend/Dockerfile, frontend/nginx.conf, docker-compose.yml, .github/workflows/ci.yml and docs/INDUSTRIAL_RUNBOOK.md.

## Current implementation boundary

The repository now contains stronger segmentation, timing recovery, bit alignment, bounded interleaver search, Viterbi/RS/LDPC building blocks, recovery orchestration, truthful unknown-Fs handling, measured-model reporting, audio recovery, containerization and CI scaffolding.

The system should not claim universal blind protocol/FEC decoding until a signal family has enough evidence and an appropriate decoder profile.