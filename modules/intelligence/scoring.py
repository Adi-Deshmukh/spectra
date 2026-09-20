"""
SPECTRA Intelligence Scoring Engine (Target Architecture Component)
"""

from typing import Dict, Any


def score_hypothesis(prediction: str, confidence_pct: float, snr_db: float) -> Dict[str, Any]:
    """Compute normalized composite intelligence score."""
    snr_factor = min(1.0, max(0.1, (snr_db + 5.0) / 30.0))
    composite_score = (confidence_pct / 100.0) * snr_factor
    return {
        "prediction": prediction,
        "confidence_pct": confidence_pct,
        "composite_score": round(composite_score, 3)
    }
