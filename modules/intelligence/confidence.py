"""
SPECTRA Intelligence Confidence Estimation
"""


def compute_confidence_level(confidence_pct: float) -> str:
    if confidence_pct > 75.0:
        return "HIGH"
    elif confidence_pct > 40.0:
        return "MEDIUM"
    else:
        return "LOW"
