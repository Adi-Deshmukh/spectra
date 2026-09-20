"""
SPECTRA Intelligence & Analysis Module
"""

from modules.intelligence.analyzer import SpectraAnalyzer
from modules.intelligence.candidates import create_candidate_hypotheses
from modules.intelligence.scoring import score_hypothesis
from modules.intelligence.evidence import aggregate_evidence
from modules.intelligence.confidence import compute_confidence_level
from modules.intelligence.explainability import format_evidence_summary

__all__ = [
    "SpectraAnalyzer",
    "create_candidate_hypotheses",
    "score_hypothesis",
    "aggregate_evidence",
    "compute_confidence_level",
    "format_evidence_summary",
]
