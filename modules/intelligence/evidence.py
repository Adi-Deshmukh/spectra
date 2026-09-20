"""
SPECTRA Evidence Aggregation Engine
"""

from typing import List, Dict, Any


def aggregate_evidence(
    top_mod: str,
    mod_conf: float,
    occupied_bw_hz: float,
    snr_db: float,
    snr_conf: str,
    interleaver_info: Dict[str, Any],
    fec_info: Dict[str, Any],
    corr_info: Dict[str, Any]
) -> List[Dict[str, Any]]:
    evidence = [
        {
            "source": "constellation",
            "observation": f"Constellation displays scatter consistent with {top_mod}",
            "strength": round(min(0.95, mod_conf / 100.0), 2)
        },
        {
            "source": "spectral_psd",
            "observation": f"Occupied bandwidth: {occupied_bw_hz/1e3:.1f} kHz",
            "strength": 0.88
        },
        {
            "source": "snr_estimator",
            "observation": f"Signal-to-Noise Ratio evaluated at {snr_db} dB ({snr_conf} Confidence)",
            "strength": 0.90
        },
        {
            "source": "interleaving_autocorr",
            "observation": interleaver_info.get("reason", "No interleaver observed"),
            "strength": round(interleaver_info.get("confidence", 0.0), 2)
        },
        {
            "source": "fec_evaluator",
            "observation": fec_info.get("reason", "Uncoded transmission"),
            "strength": round(fec_info.get("confidence", 0.0), 2)
        }
    ]

    if corr_info.get("detected", False):
        evidence.append({
            "source": "bit_correlation",
            "observation": f"Detected preamble sync word '{corr_info.get('name', '')}' at offset {corr_info.get('offset', -1)}",
            "strength": float(corr_info.get("peak_correlation", 0.0))
        })

    return evidence
