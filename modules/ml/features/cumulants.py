"""
SPECTRA Higher-Order Cumulants Feature Extraction
"""

import numpy as np
from typing import Dict


def compute_cumulants(norm_sig: np.ndarray) -> Dict[str, float]:
    """Extract C40, C42 and M20 moments."""
    if len(norm_sig) == 0:
        return {"C40": 0.0, "C42": 0.0, "M20_abs": 0.0}

    m20 = np.mean(norm_sig**2)
    m21 = np.mean(np.abs(norm_sig)**2)
    m40 = np.mean(norm_sig**4)
    m42 = np.mean((np.abs(norm_sig)**4))

    c40 = float(np.abs(m40 - 3 * (m20**2)))
    c42 = float(np.abs(m42 - np.abs(m20)**2 - 2 * (m21**2)))

    return {
        "C40": c40,
        "C42": c42,
        "M20_abs": float(np.abs(m20))
    }
