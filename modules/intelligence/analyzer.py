"""
SPECTRA Master Signal Analysis & Intelligence Orchestrator Engine
Integrates IO, Preprocessing, Spectrum, Features, Modulation ML, Synchronization,
Demodulation, Interleaving, FEC, Correlation, and Evidence Fusion into one pipeline.
"""

import uuid
import datetime
import time
import numpy as np
from scipy import stats
from typing import Dict, Any, Optional

from modules.dsp.io import parse_iq_file, parse_wav_file, parse_sigmf_meta, reconstruct_iq_from_sigmf
from modules.dsp.preprocessing import remove_dc_offset, normalize_signal, channelize
from modules.dsp.detection.segmentation import detect_signal_regions
from modules.dsp.synchronization.rrc import matched_filter_rrc
from modules.dsp.spectrum import analyze_freq_domain, compute_spectrogram, compute_constellation, estimate_snr
from modules.ml.features import extract_signal_features
from modules.ml.models.classifier import ModulationClassifierEngine
from modules.dsp.synchronization import (recover_carrier, sample_symbols, estimate_frequency_offset, estimate_symbol_rate, estimate_phase_offset, recover_timing_gardner)
from modules.dsp.demodulation import demodulate_signal
from modules.recovery.interleaving import detect_interleaver_periodicity, deinterleave_matrix
from modules.recovery.fec import evaluate_fec_hypothesis
from modules.recovery.pipeline import process_bits
from modules.recovery.payload import inspect_payload
from modules.recovery.correlation import find_preamble
from modules.intelligence.evidence import aggregate_evidence
from modules.intelligence.candidates import create_candidate_hypotheses
from modules.intelligence.hypotheses import prune_candidates
from modules.intelligence.candidate_receiver import run_modulation_candidates
from contracts import SignalMetadata, Hypothesis, AnalysisResult


class SpectraAnalyzer:
    def __init__(self, model_dir: str = "data/models"):
        self.classifier_engine = ModulationClassifierEngine(model_dir=model_dir)

    def analyze_file(
        self,
        file_bytes: bytes,
        filename: str,
        sample_rate_override: Optional[float] = None,
        ground_truth: Optional[Dict[str, Any]] = None,
        datatype: str = "auto"
    ) -> AnalysisResult:
        t_start = time.perf_counter()
        file_ext = filename.lower().split(".")[-1] if "." in filename else ""

        # 1. Parsing & Ingestion
        if file_ext == "wav":
            signal, parse_meta = parse_wav_file(file_bytes, sample_rate_override)
        elif file_ext in ["meta", "sigmf-meta"]:
            sigmf_info = parse_sigmf_meta(file_bytes)
            signal, parse_meta = reconstruct_iq_from_sigmf(file_bytes, sigmf_info)
        else:
            signal, parse_meta = parse_iq_file(file_bytes, datatype or "auto", sample_rate_override)

        sample_rate = float(parse_meta.get("sample_rate") or 0.0)
        sample_count = len(signal)
        analysis_fs = sample_rate if sample_rate > 0 else 1.0

        # 2. Preprocessing + signal detection
        clean_signal = remove_dc_offset(signal)
        norm_signal = normalize_signal(clean_signal)
        signal_regions = detect_signal_regions(norm_signal)
        primary_region = signal_regions[0] if signal_regions else None
        analysis_signal = norm_signal[primary_region.start:primary_region.end] if primary_region and primary_region.length >= 128 else norm_signal

        # Preprocessing audit
        preprocessing_audit = {
            "actions": ["DC Offset Removed", "Unit Power Normalized", "I/Q Quadrature Verification"],
            "original_samples": sample_count,
            "preprocessed_samples": len(norm_signal),
            "effective_sample_rate": sample_rate,
            "signal_regions": [{"start": r.start, "end": r.end, "peak_snr_db": r.peak_snr_db, "confidence": r.confidence} for r in signal_regions],
            "primary_region": {"start": primary_region.start, "end": primary_region.end} if primary_region else None,
            "peak_magnitude": float(np.max(np.abs(norm_signal))) if len(norm_signal) > 0 else 0.0,
            "rms_magnitude": float(np.sqrt(np.mean(np.abs(norm_signal)**2))) if len(norm_signal) > 0 else 0.0,
            "signal_power_db": float(10 * np.log10(np.mean(np.abs(norm_signal)**2) + 1e-12)) if len(norm_signal) > 0 else 0.0
        }

        # 3. Time Domain Stats and Downsampled Chart Data
        mag = np.abs(norm_signal) if len(norm_signal) > 0 else np.array([0.0])
        phase = np.angle(norm_signal) if len(norm_signal) > 0 else np.array([0.0])
        rms_val = float(np.sqrt(np.mean(mag**2)))
        peak_val = float(np.max(mag))
        crest_val = float(peak_val / (rms_val + 1e-12))
        kurt_val = float(stats.kurtosis(mag)) if len(mag) > 3 else 0.0
        skew_val = float(stats.skew(mag)) if len(mag) > 3 else 0.0
        duration_s = float(len(norm_signal) / sample_rate) if sample_rate > 0 else 0.0

        time_stats = {
            "mean": float(np.mean(mag)),
            "variance": float(np.var(mag)),
            "rms": rms_val,
            "peak": peak_val,
            "crest_factor": crest_val,
            "kurtosis": kurt_val,
            "skewness": skew_val,
            "duration_seconds": round(duration_s, 6),
            "sample_count": len(norm_signal)
        }

        # Downsample waveform for smooth UI rendering (up to 1500 points)
        step = max(1, len(norm_signal) // 1500)
        t_arr = (np.arange(0, len(norm_signal), step) / sample_rate) if sample_rate > 0 else np.arange(0, len(norm_signal), step)
        time_chart_data = {
            "time": t_arr.tolist(),
            "x_units": "seconds" if sample_rate > 0 else "samples",
            "i": norm_signal.real[::step].tolist(),
            "q": norm_signal.imag[::step].tolist(),
            "magnitude": mag[::step].tolist(),
            "phase": phase[::step].tolist(),
            "finite_point_count": len(t_arr)
        }

        # 4. Spectral & Feature Analysis
        freq_info = analyze_freq_domain(analysis_signal, analysis_fs)
        spectrogram_info = compute_spectrogram(analysis_signal, analysis_fs)
        snr_info = estimate_snr(analysis_signal)
        feat_vec, feat_report = extract_signal_features(analysis_signal, analysis_fs)

        # 5. Multi-Modal ML Classification
        ml_res = self.classifier_engine.classify_signal(
            iq_signal=analysis_signal if parse_meta.get("format") != "WAV" else None,
            wav_signal=analysis_signal if parse_meta.get("format") == "WAV" else None,
            sample_rate=analysis_fs,
            conservative_confidence=False
        )

        top_mod = str(ml_res["prediction"])
        mod_conf = float(ml_res["confidence"])

        # Fallback Triggers & Joint Evidence Evaluation
        snr_val = float(snr_info.get("snr_db", 0.0))
        const_var = float(np.var(np.abs(norm_signal))) if len(norm_signal) > 0 else 0.0
        occupied_bw = float(freq_info.get("characteristics", {}).get("occupied_bandwidth_hz", 0.0))
        is_constant_envelope = crest_val < 1.35

        conflicts = []
        unknown_reason = None

        if snr_val < -3.0 or len(norm_signal) == 0:
            unknown_reason = f"Signal-to-Noise Ratio ({snr_val:.1f} dB) below minimum detection floor (-3.0 dB)"
            top_mod = "UNKNOWN"
            mod_conf = 10.0
        elif const_var > 3.0 or peak_val == 0.0:
            unknown_reason = f"Extreme constellation dispersion (magnitude variance = {const_var:.2f})"
            top_mod = "UNKNOWN"
            mod_conf = 15.0

        # Multi-modal conflict detection
        if top_mod in ["16QAM", "64QAM"] and is_constant_envelope and snr_val > 5.0:
            conflicts.append("Model predicted multi-amplitude QAM, but measured signal exhibits constant envelope (crest factor < 1.35)")
        if top_mod in ["2FSK", "4FSK"] and occupied_bw < 500.0 and snr_val > 5.0:
            conflicts.append("Model predicted FSK, but occupied bandwidth is narrowband without tone splitting")

        candidates = ml_res.get("candidates", [])
        if len(candidates) >= 2 and top_mod != "UNKNOWN":
            c0 = candidates[0].get("confidence_pct", 0.0) if isinstance(candidates[0], dict) else getattr(candidates[0], "confidence_pct", 0.0)
            c1 = candidates[1].get("confidence_pct", 0.0) if isinstance(candidates[1], dict) else getattr(candidates[1], "confidence_pct", 0.0)
            m0 = candidates[0].get("modulation", "") if isinstance(candidates[0], dict) else getattr(candidates[0], "modulation", "")
            m1 = candidates[1].get("modulation", "") if isinstance(candidates[1], dict) else getattr(candidates[1], "modulation", "")
            diff_conf = abs(c0 - c1)
            if diff_conf < 8.0 and c0 < 45.0:
                conflicts.append(f"Ambiguous prediction between {m0} ({c0}%) and {m1} ({c1}%)")

        conflicting_evidence = len(conflicts) > 0

        # 6. Coarse frequency / phase / symbol-rate estimation.
        # This is not a Costas loop or a full timing-recovery PLL.
        if sample_rate > 0:
            freq_est = estimate_frequency_offset(analysis_signal, sample_rate, modulation_hint=top_mod)
            frequency_offset_hz = float(freq_est.get("offset_hz", 0.0))
            frequency_confidence = float(freq_est.get("confidence", 0.0))
        else:
            freq_est = {"offset_hz": 0.0, "confidence": 0.0, "method": "Absolute Fs unknown"}
            frequency_offset_hz = 0.0
            frequency_confidence = 0.0
        # A strong, narrowband offset is suitable for channelization. Baseband
        # signals and wide signals are left untouched to avoid removing useful
        # modulation content.
        dominant_hz = float(freq_info.get("characteristics", {}).get("dominant_frequency_hz", 0.0))
        bw_hz = float(freq_info.get("characteristics", {}).get("occupied_bandwidth_hz", 0.0))
        receiver_signal = analysis_signal
        receiver_fs = sample_rate
        channel_info = {"applied": False, "reason": "Not enough absolute metadata for channelization"}
        if sample_rate > 0 and bw_hz > 0 and abs(dominant_hz) > 0.25 * bw_hz:
            receiver_signal, receiver_fs, channel_info = channelize(analysis_signal, sample_rate, dominant_hz, bw_hz)
        synced_signal = receiver_signal

        symbol_rate_est = estimate_symbol_rate(synced_signal, receiver_fs if receiver_fs > 0 else None, modulation_hint=top_mod)
        estimated_symbol_rate = float(symbol_rate_est.get("symbol_rate_hz", 0.0))
        sps_est = int(symbol_rate_est.get("samples_per_symbol", 0))
        timing_confidence = float(symbol_rate_est.get("confidence", 0.0))
        symbols = np.array([], dtype=np.complex64)
        timing_error = 0.0
        if sps_est >= 2 and timing_confidence >= 0.35:
            filtered = matched_filter_rrc(synced_signal, float(sps_est), rolloff=0.35)
            symbols, timing_error = recover_timing_gardner(filtered, float(sps_est), max_symbols=200000)
            if len(symbols) == 0:
                symbols = sample_symbols(filtered, samples_per_symbol=sps_est)


        # 7–10. Adaptive modulation testing and bounded recovery.
        candidate_bundle = run_modulation_candidates(
            symbols,
            ml_res.get("candidates", []),
            sample_rate=sample_rate,
            symbol_rate=estimated_symbol_rate or (receiver_fs / sps_est if receiver_fs > 0 and sps_est else 0.0),
        )
        best_mod_candidate = candidate_bundle.get("best", {})
        if best_mod_candidate.get("status") == "tested" and best_mod_candidate.get("score", 0.0) > 0.45:
            top_mod = str(best_mod_candidate.get("modulation", top_mod))
            mod_conf = round(float(best_mod_candidate.get("score", 0.0)) * 100.0, 1)
        phase_est = estimate_phase_offset(symbols, modulation_hint=top_mod)
        phase_offset_degrees = float(phase_est.get("offset_degrees", 0.0))
        phase_confidence = float(phase_est.get("confidence", 0.0))

        if best_mod_candidate.get("symbols") is not None:
            symbols = np.asarray(best_mod_candidate.get("symbols"), dtype=np.complex64)
        raw_bits = np.asarray(best_mod_candidate.get("raw_bits", np.array([], dtype=np.uint8)), dtype=np.uint8)
        recovery = best_mod_candidate.get("recovery")
        if recovery is None and len(raw_bits) >= 16:
            recovery = process_bits(raw_bits, max_alignment=4, max_interleaver=12)
        recovery = recovery or {"alignment": None, "interleaving": {}, "fec": {"scheme": "Unknown / Insufficient Evidence", "confidence": 0.0}, "correlation": find_preamble(raw_bits), "bits": raw_bits, "hypotheses": []}
        recovery_bits = np.asarray(recovery.get("bits", raw_bits), dtype=np.uint8)
        inter_raw = recovery.get("interleaving", {}) or {}
        interleaver_info = {
            "pattern": inter_raw.get("type", inter_raw.get("pattern", "None / Unvalidated")),
            "confidence": float(inter_raw.get("confidence", inter_raw.get("score", 0.0))),
            "parameters": inter_raw.get("parameters", {}),
            "reason": "Selected by bounded downstream FEC/frame validation." if inter_raw.get("type") else "No validated interleaver hypothesis."
        }
        fec_info = recovery.get("fec", {}) or {"scheme": "Unknown / Insufficient Evidence", "confidence": 0.0}
        corr_info = recovery.get("correlation", find_preamble(recovery_bits))
        decoded_bits = np.asarray(recovery.get("decoded_bits", []), dtype=np.uint8)
        payload_bits = decoded_bits if len(decoded_bits) > 0 and bool(fec_info.get("decoder_valid")) else recovery_bits
        payload_info = inspect_payload(payload_bits)
        deinterleaved_bits = recovery_bits

        # 11. Constellation Data Construction
        c_step = max(1, len(norm_signal) // 1500)
        c_sub = norm_signal[::c_step]
        max_c = np.max(np.abs(norm_signal)) if len(norm_signal) > 0 else 1.0
        norm_c_sub = c_sub / (max_c + 1e-12)

        s_step = max(1, len(symbols) // 1000)
        s_sub = symbols[::s_step] if len(symbols) > 0 else np.array([], dtype=np.complex64)

        constellation_data = {
            "raw": {"i": c_sub.real.tolist(), "q": c_sub.imag.tolist()},
            "normalized": {"i": norm_c_sub.real.tolist(), "q": norm_c_sub.imag.tolist()},
            "symbol_sampled": {"i": s_sub.real.tolist(), "q": s_sub.imag.tolist()},
            "total_points": len(c_sub),
            "timing": {
                "reliable": bool(sps_est >= 2 and timing_confidence >= 0.35),
                "confidence": round(timing_confidence, 3),
                "samples_per_symbol": sps_est if sps_est >= 2 else None,
                "reason": (
                    f"Estimated {sps_est} samples/symbol using envelope periodicity"
                    if sps_est >= 2 and timing_confidence >= 0.35
                    else "Symbol timing not reliably estimated"
                )
            }
        }

        # 12. Evidence Aggregation & Explainability Engine
        evidence = aggregate_evidence(
            top_mod=top_mod,
            mod_conf=mod_conf,
            occupied_bw_hz=float(freq_info["characteristics"].get("occupied_bandwidth_hz", 0.0)),
            snr_db=float(snr_info["snr_db"]),
            snr_conf=str(snr_info["confidence"]),
            interleaver_info=interleaver_info,
            fec_info=fec_info,
            corr_info=corr_info
        )

        for conf_msg in conflicts:
            evidence.append({
                "source": "conflict_detector",
                "observation": conf_msg,
                "strength": 0.80
            })

        hypotheses = create_candidate_hypotheses(
            top_mod, mod_conf, evidence, candidates=ml_res.get("candidates", [])
        )

        # 13. Modulation Prediction Structure
        mod_prediction = {
            "mode": ml_res.get("mode", "IQ Only"),
            "prediction": top_mod,
            "confidence": mod_conf,
            "confidence_label": f"{mod_conf:.1f}% model score" if not unknown_reason else unknown_reason,
            "candidates": ml_res.get("candidates", [
                {"modulation": top_mod, "confidence_pct": mod_conf}
            ]),
            "mode_comparisons": ml_res.get("mode_comparisons", {
                "iq_only": f"{top_mod} ({mod_conf:.1f}%)",
                "wav_only": "N/A",
                "fused": f"{top_mod} ({mod_conf:.1f}%)"
            })
        }


        # 14. Advanced Detection Results
        fec_detection = {
            "result": fec_info.get("scheme", "None / Uncoded"),
            "confidence_pct": round(float(fec_info.get("confidence", 0.0)) * 100.0, 1),
            "status": fec_info.get("reason", "Evaluated via Viterbi & Polynomial Metric"),
            "candidate_scheme": fec_info.get("scheme", "None"),
            "evidence_used": [
                (
                    f"Viterbi hypothesis residual: {fec_info.get('residual_codeword_error')}"
                    if fec_info.get("residual_codeword_error") is not None
                    else "No validated FEC measurement available"
                ),
                fec_info.get("reason", "FEC hypothesis not validated")
            ]
        }

        interleaving_detection = {
            "result": interleaver_info.get("pattern", "None / Uninterleaved"),
            "confidence_pct": round(float(interleaver_info.get("confidence", 0.0)) * 100.0, 1),
            "status": interleaver_info.get("reason", "Bit-stream autocorrelation analysis"),
            "pattern": interleaver_info.get("pattern", "None"),
            "evidence_used": [
                f"Autocorrelation periodicity test: {interleaver_info.get('reason', 'None')}",
                f"Matrix depth: {interleaver_info.get('rows', 1)}x{interleaver_info.get('cols', 1)}"
            ]
        }

        # 15. Parameter Table
        gt_dict = ground_truth or {}
        param_table = [
            {
                "parameter": "Modulation Scheme",
                "result": top_mod,
                "source": "Multi-Modal Feature Classifier",
                "confidence": f"{mod_conf:.1f}%",
                "ground_truth": gt_dict.get("modulation", "Unknown")
            },
            {
                "parameter": "Carrier / Center Freq",
                "result": f"{parse_meta.get('center_frequency', 0.0) or 0.0:.1f} Hz",
                "source": parse_meta.get("metadata_source", "Header / SigMF"),
                "confidence": "Metadata supplied" if parse_meta.get("center_frequency") else "Unknown",
                "ground_truth": str(gt_dict.get("carrier_freq", "N/A"))
            },
            {
                "parameter": "Symbol Rate",
                "result": f"{estimated_symbol_rate / 1e3:.1f} kSps (estimated)" if estimated_symbol_rate > 0 else "Unknown",
                "source": symbol_rate_est.get("method", "Waveform estimator"),
                "confidence": f"{timing_confidence * 100.0:.1f}%" if estimated_symbol_rate > 0 else "Unknown",
                "ground_truth": str(gt_dict.get("symbol_rate", "N/A"))
            },
            {
                "parameter": "Signal-to-Noise Ratio",
                "result": f"{snr_info['snr_db']} dB",
                "source": "M2M4 Moments + Spectral Noise",
                "confidence": snr_info["confidence"],
                "ground_truth": f"{gt_dict.get('snr_db')} dB" if "snr_db" in gt_dict else "N/A"
            },
            {
                "parameter": "Occupied Bandwidth",
                "result": (
                    f"{freq_info['characteristics'].get('occupied_bandwidth_hz', 0.0) / 1e3:.1f} kHz"
                    if sample_rate > 0
                    else f"{freq_info['characteristics'].get('occupied_bandwidth_hz', 0.0):.5f} cycles/sample"
                ),
                "source": "Welch 99% PSD Integration",
                "confidence": "High" if sample_rate > 0 else "Relative (absolute Fs unknown)",
                "ground_truth": "N/A"
            },
            {
                "parameter": "FEC Scheme",
                "result": fec_info.get("scheme", "None"),
                "source": "Bounded multi-family FEC hypothesis testing",
                "confidence": f"{float(fec_info.get('confidence', 0.0)) * 100:.1f}%",
                "ground_truth": gt_dict.get("fec_scheme", "None")
            },
            {
                "parameter": "Interleaving Pattern",
                "result": interleaver_info.get("pattern", "None"),
                "source": "Bit-stream periodicity candidate",
                "confidence": f"{float(interleaver_info.get('confidence', 0.0)) * 100:.1f}%",
                "ground_truth": gt_dict.get("interleaving_pattern", "None")
            }
        ]

        # 16. Explainability & Analysis Evidence
        bw_val = float(freq_info["characteristics"].get("occupied_bandwidth_hz", 0.0))
        explainability_evidence = [
            {
                "check": "Physical Spectral Occupancy",
                "detail": f"Measured occupied bandwidth: {bw_val/1e3:.1f} kHz. Symbol-rate estimate: {estimated_symbol_rate/1e3:.1f} kSps." if estimated_symbol_rate > 0 else f"Measured occupied bandwidth: {bw_val/1e3:.1f} kHz; symbol rate remains unknown."
            },
            {
                "check": "Higher-Order Cumulant Test",
                "detail": f"C40={feat_report.get('cumulants', {}).get('C40', 0.0):.3f}, C42={feat_report.get('cumulants', {}).get('C42', 0.0):.3f}; supporting statistics, not unique proof, for {top_mod}."
            },
            {
                "check": "SNR Floor Consistency",
                "detail": f"Estimated SNR of {snr_info['snr_db']} dB; confidence should be interpreted alongside the classifier and downstream validation evidence."
            },
            {
                "check": "Carrier & Symbol Lock",
                "detail": (
                    f"Coarse frequency estimate {frequency_offset_hz:.2f} Hz; phase estimate "
                    f"{phase_offset_degrees:.2f} degrees; samples/symbol {sps_est}."
                    if sps_est >= 2 and timing_confidence >= 0.35
                    else "No verified carrier/timing lock was established."
                )
            }
        ]

        analysis_evidence = [
            {
                "feature": "Spectral Bandwidth (99%)",
                "value": (f"{bw_val/1e3:.1f} kHz" if sample_rate > 0 else f"{bw_val:.5f} cycles/sample"),
                "interpretation": (
                    f"Estimated symbol rate {estimated_symbol_rate/1e3:.1f} kSps."
                    if estimated_symbol_rate > 0 else
                    "Symbol rate was not reliably estimated."
                )
            },
            {
                "feature": "C40 / C42 Higher Cumulants",
                "value": f"C40={feat_report.get('cumulants', {}).get('C40', 0.0):.2f}, C42={feat_report.get('cumulants', {}).get('C42', 0.0):.2f}",
                "interpretation": f"Statistical cumulants provide supporting evidence for {top_mod}; they do not uniquely verify it."
            },
            {
                "feature": "Estimated Channel SNR",
                "value": f"{snr_info['snr_db']} dB",
                "interpretation": f"Channel condition evaluated with {snr_info['confidence']} confidence."
            },
            {
                "feature": "Instantaneous Frequency Var",
                "value": f"{feat_report.get('iq_domain', {}).get('inst_freq_std', 0.0):.1f} Hz",
                "interpretation": "Frequency variance differentiates FSK tone shifts from constant-envelope PSK."
            }
        ]

        # 17. Metadata Object
        metadata = SignalMetadata(
            filename=filename,
            file_type=parse_meta.get("format", "IQ"),
            format=parse_meta.get("format", "IQ"),
            file_size_bytes=len(file_bytes),
            sample_count=sample_count,
            duration_seconds=round(parse_meta.get("duration_seconds", duration_s), 4),
            sample_rate=sample_rate,
            sample_rate_source=(
                "User Override" if sample_rate_override else
                parse_meta.get("sample_rate_source", "Unknown")
            ),
            center_frequency=parse_meta.get("center_frequency") or 0.0,
            channels=parse_meta.get("channels", 1),
            sample_format=parse_meta.get("datatype", "complex64"),
            datatype=parse_meta.get("datatype", "complex64"),
            metadata_source=parse_meta.get("metadata_source", "Header / SigMF")
        )

        analysis_id = str(uuid.uuid4())
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

        # Build complete AnalysisResult
        return AnalysisResult(
            id=analysis_id,
            timestamp=timestamp,
            filename=filename,
            metadata=metadata,
            snr_db=float(snr_info["snr_db"]),
            occupied_bandwidth_hz=bw_val,
            estimated_symbol_rate=float(estimated_symbol_rate),
            modulation_candidates=hypotheses,
            top_modulation=top_mod,
            modulation_confidence=mod_conf,
            synchronization_status={
                "carrier_sync": "Coarse frequency-offset candidate (not auto-corrected)" if frequency_confidence >= 0.35 else "Frequency offset not reliably estimated",
                "timing_sync": f"Estimated {sps_est} samples/symbol" if sps_est >= 2 and timing_confidence >= 0.35 else "Timing not reliably estimated",
                "frequency_offset_hz": round(frequency_offset_hz, 3),
                "frequency_confidence": round(frequency_confidence, 3),
                "phase_offset_degrees": round(phase_offset_degrees, 3),
                "phase_confidence": round(phase_confidence, 3),
                "timing_confidence": round(timing_confidence, 3),
                "timing_error_metric": round(float(timing_error), 6),
                "channelizer": channel_info,
            },
            fec_candidate=fec_info,
            interleaving_candidate=interleaver_info,
            demodulated_bits_sample=recovery_bits[:64].tolist(),
            evidence_breakdown=evidence,
            preprocessing_audit=preprocessing_audit,
            time_domain={
                "stats": time_stats,
                "chart_data": time_chart_data
            },
            freq_domain={
                "characteristics": {
                    "dominant_frequency_hz": float(freq_info["characteristics"].get("dominant_frequency_hz", 0.0)),
                    "occupied_bandwidth_hz": bw_val,
                    "bandwidth_3db_hz": float(freq_info["characteristics"].get("bandwidth_3db_hz", 0.0)),
                    "spectral_centroid_hz": float(freq_info["characteristics"].get("spectral_centroid_hz", 0.0)),
                    "spectral_bandwidth_hz": float(freq_info["characteristics"].get("spectral_bandwidth_hz", 0.0)),
                    "spectral_flatness": float(freq_info["characteristics"].get("spectral_flatness", 0.0)),
                    "spectral_entropy": float(feat_report.get("frequency_domain", {}).get("spectral_entropy", 0.0)),
                    "frequency_label": ("Baseband complex" if parse_meta.get("format") != "WAV" else "Audio baseband") if sample_rate > 0 else "Normalized frequency (absolute Fs unknown)",
                    "frequency_units": "kHz" if sample_rate > 0 else "cycles/sample"
                },
                "chart_data": freq_info["chart_data"]
            },
            spectrogram={
                "params": {"nperseg": 256, "noverlap": 128, "nfft": 256, "window": "hann"},
                "time": spectrogram_info["time"],
                "freq": spectrogram_info["freq"],
                "z_db": spectrogram_info["z_db"]
            },
            constellation=constellation_data,
            snr={
                "snr_db": float(snr_info["snr_db"]),
                "snr_m2m4_db": float(snr_info.get("snr_m2m4_db", snr_info["snr_db"])),
                "snr_spectral_db": float(snr_info.get("snr_spectral_db", snr_info["snr_db"])),
                "confidence": str(snr_info["confidence"]),
                "method": str(snr_info["method"])
            },
            features=feat_report,
            inference_mode=ml_res.get("mode", "IQ Only"),
            modulation_prediction=mod_prediction,
            fec_detection=fec_detection,
            interleaving_detection=interleaving_detection,
            parameter_table=param_table,
            explainability_evidence=explainability_evidence,
            analysis_evidence=analysis_evidence,
            conflicting_evidence=conflicting_evidence,
            is_demo_signal=bool(ground_truth is not None),
            processing_time_ms=round((time.perf_counter() - t_start) * 1000.0, 2),
            ground_truth_comparison=ground_truth,
            recovery_trace={
                "alignment": recovery.get("alignment"),
                "interleaving": recovery.get("interleaving"),
                "fec": recovery.get("fec"),
                "hypotheses": recovery.get("hypotheses", [])[:10],
                "modulation_candidates_tested": candidate_bundle.get("tested_candidates", []),
                "modulation_beam_size": candidate_bundle.get("beam_size", 0),
            },
            final_recovery={
                "status": (
                    "validated recovery candidate" if recovery.get("fec", {}).get("decoder_valid") or float((corr_info or {}).get("peak_correlation", 0.0)) >= 0.75
                    else "bits recovered; payload unvalidated"
                ) if len(recovery_bits) else "not recovered",
                "bit_count": int(len(recovery_bits)),
                "preamble": corr_info,
                "payload": payload_info,
            }
        )
