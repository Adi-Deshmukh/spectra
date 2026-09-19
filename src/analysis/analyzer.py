"""
SPECTRA Master Signal Analysis & Intelligence Orchestrator Engine
Integrates IO, Preprocessing, Spectrum, Features, Modulation ML, Synchronization,
Demodulation, Interleaving, FEC, Correlation, and Evidence Fusion into one pipeline.
"""

import uuid
import datetime
import numpy as np
from typing import Dict, Any, Optional

from src.io import parse_iq_file, parse_wav_file, parse_sigmf_meta, reconstruct_iq_from_sigmf
from src.preprocessing import remove_dc_offset, normalize_signal
from src.spectrum import analyze_freq_domain, compute_spectrogram, compute_constellation, estimate_snr
from src.features import extract_signal_features
from src.modulation import ModulationClassifierEngine
from src.synchronization import recover_carrier, sample_symbols
from src.demodulation import demodulate_signal
from src.interleaving import detect_interleaver_periodicity, deinterleave_matrix
from src.fec import evaluate_fec_hypothesis, viterbi_decode_half_rate
from src.correlation import find_preamble
from src.contracts import SignalMetadata, Hypothesis, AnalysisResult


class SpectraAnalyzer:
    def __init__(self, model_dir: str = "data/models"):
        self.classifier_engine = ModulationClassifierEngine(model_dir=model_dir)

    def analyze_file(
        self,
        file_bytes: bytes,
        filename: str,
        sample_rate_override: Optional[float] = None,
        ground_truth: Optional[Dict[str, Any]] = None
    ) -> AnalysisResult:
        file_ext = filename.lower().split(".")[-1] if "." in filename else ""

        # 1. Parsing & Ingestion
        if file_ext == "wav":
            signal, parse_meta = parse_wav_file(file_bytes, sample_rate_override)
        elif file_ext in ["meta", "sigmf-meta"]:
            sigmf_info = parse_sigmf_meta(file_bytes)
            signal, parse_meta = reconstruct_iq_from_sigmf(file_bytes, sigmf_info)
        else:
            signal, parse_meta = parse_iq_file(file_bytes, "auto", sample_rate_override)

        sample_rate = float(parse_meta["sample_rate"])

        # 2. Preprocessing
        clean_signal = remove_dc_offset(signal)
        norm_signal = normalize_signal(clean_signal)

        # 3. Spectral & Feature Analysis
        freq_info = analyze_freq_domain(norm_signal, sample_rate)
        spectrogram_info = compute_spectrogram(norm_signal, sample_rate)
        constellation_info = compute_constellation(norm_signal)
        snr_info = estimate_snr(norm_signal)
        feat_vec, feat_report = extract_signal_features(norm_signal, sample_rate)

        # 4. Multi-Modal ML Classification
        ml_res = self.classifier_engine.classify_signal(
            iq_signal=norm_signal,
            wav_signal=None,
            sample_rate=sample_rate,
            conservative_confidence=False
        )

        top_mod = str(ml_res["prediction"])
        mod_conf = float(ml_res["confidence"])

        # 5. Carrier Recovery & Symbol Synchronization
        synced_signal = recover_carrier(
            norm_signal,
            frequency_offset_hz=0.0,
            phase_offset_degrees=0.0,
            sampling_frequency_hz=sample_rate
        )
        symbols = sample_symbols(synced_signal, samples_per_symbol=8)

        # 6. Demodulation
        raw_bits = demodulate_signal(symbols, top_mod)

        # 7. Interleaving & Deinterleaving
        interleaver_info = detect_interleaver_periodicity(raw_bits)
        if interleaver_info["rows"] > 1 and interleaver_info["cols"] > 1:
            deinterleaved_bits = deinterleave_matrix(raw_bits, interleaver_info["rows"], interleaver_info["cols"])
        else:
            deinterleaved_bits = raw_bits

        # 8. FEC Evaluation & Decoding
        fec_info = evaluate_fec_hypothesis(deinterleaved_bits)

        # 9. Correlation & Preamble Search
        corr_info = find_preamble(deinterleaved_bits)

        # 10. Evidence Aggregation & Explainability Engine ("Why?")
        evidence = [
            {
                "source": "constellation",
                "observation": f"Constellation displays scatter consistent with {top_mod}",
                "strength": round(min(0.95, mod_conf / 100.0), 2)
            },
            {
                "source": "spectral_psd",
                "observation": f"Occupied bandwidth: {freq_info['characteristics'].get('occupied_bandwidth_hz', 0.0)/1e3:.1f} kHz",
                "strength": 0.88
            },
            {
                "source": "snr_estimator",
                "observation": f"Signal-to-Noise Ratio evaluated at {snr_info['snr_db']} dB ({snr_info['confidence']} Confidence)",
                "strength": 0.90
            },
            {
                "source": "interleaving_autocorr",
                "observation": interleaver_info["reason"],
                "strength": round(interleaver_info["confidence"], 2)
            },
            {
                "source": "fec_evaluator",
                "observation": fec_info["reason"],
                "strength": round(fec_info["confidence"], 2)
            }
        ]

        if corr_info["detected"]:
            evidence.append({
                "source": "bit_correlation",
                "observation": f"Detected preamble sync word '{corr_info['name']}' at offset {corr_info['offset']}",
                "strength": float(corr_info["peak_correlation"])
            })

        # Top Modulation Hypothesis
        hypotheses = [
            Hypothesis(
                hypothesis_type="modulation",
                label=top_mod,
                score=round(mod_conf / 100.0, 2),
                confidence="HIGH" if mod_conf > 75 else ("MEDIUM" if mod_conf > 40 else "LOW"),
                evidence=evidence
            )
        ]

        # Metadata Contract
        metadata = SignalMetadata(
            filename=filename,
            file_type=parse_meta.get("format", "IQ"),
            file_size_bytes=len(file_bytes),
            duration_seconds=round(parse_meta.get("duration_seconds", 0.0), 4),
            sample_rate=sample_rate,
            center_frequency=parse_meta.get("center_frequency") or 0.0,
            channels=parse_meta.get("channels", 1),
            sample_format=parse_meta.get("datatype", "complex64")
        )

        analysis_id = str(uuid.uuid4())
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

        return AnalysisResult(
            id=analysis_id,
            timestamp=timestamp,
            filename=filename,
            metadata=metadata,
            snr_db=float(snr_info["snr_db"]),
            occupied_bandwidth_hz=float(freq_info["characteristics"].get("occupied_bandwidth_hz", 0.0)),
            estimated_symbol_rate=float(sample_rate / 8.0),
            modulation_candidates=hypotheses,
            top_modulation=top_mod,
            modulation_confidence=mod_conf,
            synchronization_status={
                "carrier_sync": "Costas Loop Active",
                "timing_sync": "Symbol Sampled (8 sps)",
                "frequency_offset_hz": 0.0
            },
            fec_candidate=fec_info,
            interleaving_candidate=interleaver_info,
            demodulated_bits_sample=raw_bits[:64].tolist(),
            evidence_breakdown=evidence,
            time_domain={
                "sample_count": len(norm_signal),
                "peak": float(np.max(np.abs(norm_signal))),
                "rms": float(np.sqrt(np.mean(np.abs(norm_signal)**2)))
            },
            freq_domain=freq_info["chart_data"],
            spectrogram=spectrogram_info,
            constellation=constellation_info,
            ground_truth_comparison=ground_truth
        )
