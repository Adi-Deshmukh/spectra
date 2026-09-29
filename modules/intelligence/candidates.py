"""Candidate hypothesis generation."""

from __future__ import annotations
from typing import List, Sequence, Mapping, Any
from contracts.hypothesis import Hypothesis


def create_candidate_hypotheses(
    top_mod: str,
    confidence_pct: float,
    evidence: List[dict],
    candidates: Sequence[Mapping[str, Any]] | None = None,
) -> List[Hypothesis]:
    """Create hypotheses for the top available ML candidates."""
    raw = list(candidates or [])
    if not raw:
        raw = [{"modulation": top_mod, "confidence_pct": confidence_pct}]

    hypotheses: list[Hypothesis] = []
    for item in raw[:5]:
        label = str(item.get("modulation", top_mod))
        score = max(0.0, min(1.0, float(item.get("confidence_pct", 0.0)) / 100.0))
        confidence = "HIGH" if score >= 0.75 else ("MEDIUM" if score >= 0.4 else "LOW")
        hypotheses.append(Hypothesis(
            hypothesis_type="modulation",
            label=label,
            score=round(score, 3),
            confidence=confidence,
            evidence=evidence,
        ))
    return hypotheses
