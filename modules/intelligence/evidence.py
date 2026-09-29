"""SPECTRA evidence aggregation.

Strengths are normalized heuristic support values, not calibrated probabilities.
"""

from __future__ import annotations
from typing import List, Dict, Any


def aggregate_evidence(
    top_mod: str,
    mod_conf: float,
    occupied_bw_hz: float,
    snr_db: float,
    snr_conf: str,
    interleaver_info: Dict[str, Any],
    fec_info: Dict[str, Any],
    corr_info: Dict[str, Any],
) -> List[Dict[str, Any]]:
    mod_strength = float(max(0.0, min(0.95, mod_conf / 100.0)))
    snr_strength = float(max(0.0, min(0.95, (snr_db + 5.0) / 25.0)))
    bw_strength = 0.35 if occupied_bw_hz > 0 else 0.0

    evidence = [
        {
            "source": "constellation",
            "observation": f"Classifier score supporting {top_mod}; not a calibrated probability",
            "strength": round(mod_strength, 3),
        },
        {
            "source": "spectral_psd",
            "observation": f"Measured occupied bandwidth: {occupied_bw_hz/1e3:.1f} kHz",
            "strength": round(bw_strength, 3),
        },
        {
            "source": "snr_estimator",
            "observation": f"SNR estimate: {snr_db:.2f} dB ({snr_conf})",
            "strength": round(snr_strength, 3),
        },
        {
            "source": "interleaving_autocorr",
            "observation": interleaver_info.get("reason", "No interleaver evidence"),
            "strength": round(float(interleaver_info.get("confidence", 0.0)), 3),
        },
        {
            "source": "fec_evaluator",
            "observation": fec_info.get("reason", "No FEC evidence"),
            "strength": round(float(fec_info.get("confidence", 0.0)), 3),
        },
    ]

    if corr_info.get("detected"):
        evidence.append({
            "source": "bit_correlation",
            "observation": (
                f"Detected preamble '{corr_info.get('name', '')}' "
                f"at bit offset {corr_info.get('offset', -1)}"
            ),
            "strength": float(corr_info.get("peak_correlation", 0.0)),
        })
    return evidence
