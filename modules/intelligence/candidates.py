"""
SPECTRA Intelligence Candidates Generation (Target Architecture Component)
"""

from typing import List
from contracts.hypothesis import Hypothesis


def create_candidate_hypotheses(
    top_mod: str,
    confidence_pct: float,
    evidence: List[dict]
) -> List[Hypothesis]:
    """Build standardized candidate hypotheses."""
    confidence_level = "HIGH" if confidence_pct > 75 else ("MEDIUM" if confidence_pct > 40 else "LOW")
    return [
        Hypothesis(
            hypothesis_type="modulation",
            label=top_mod,
            score=round(confidence_pct / 100.0, 2),
            confidence=confidence_level,
            evidence=evidence
        )
    ]
