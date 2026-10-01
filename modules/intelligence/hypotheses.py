"""Adaptive hypothesis management for signal interpretation."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any

@dataclass
class Candidate:
    label: str
    stage: str
    score: float
    state: dict[str, Any] = field(default_factory=dict)
    evidence: list[dict[str, Any]] = field(default_factory=list)

    def add_evidence(self, source: str, value: float, detail: str) -> "Candidate":
        self.evidence.append({"source": source, "value": float(value), "detail": detail})
        return self


def prune_candidates(candidates: list[Candidate], *, top_k: int = 3, min_score: float = -1e9, min_relative_to_best: float = 0.45) -> list[Candidate]:
    if not candidates:
        return []
    ranked = sorted(candidates, key=lambda c: c.score, reverse=True)
    best = ranked[0].score
    survivors = [c for c in ranked if c.score >= min_score and (best == 0 or c.score >= best * min_relative_to_best)]
    return survivors[:max(1, int(top_k))]


def normalized_rank(scores: dict[str, float]) -> list[dict[str, Any]]:
    if not scores:
        return []
    vals = {k: max(0.0, float(v)) for k, v in scores.items()}
    total = sum(vals.values()) or 1.0
    return [{"label": k, "score": v / total} for k, v in sorted(vals.items(), key=lambda kv: kv[1], reverse=True)]
