"""
Unit tests for Intelligence Scoring, Evidence Aggregation, and Candidates.
"""

import pytest
from modules.intelligence.candidates import create_candidate_hypotheses
from modules.intelligence.scoring import score_hypothesis
from modules.intelligence.confidence import compute_confidence_level


def test_compute_confidence_level():
    assert compute_confidence_level(90.0) == "HIGH"
    assert compute_confidence_level(50.0) == "MEDIUM"
    assert compute_confidence_level(20.0) == "LOW"


def test_score_hypothesis():
    score = score_hypothesis("QPSK", 95.0, 15.0)
    assert score["prediction"] == "QPSK"
    assert score["composite_score"] > 0.0


def test_create_candidate_hypotheses():
    hypotheses = create_candidate_hypotheses("BPSK", 88.0, [{"source": "snr", "observation": "high", "strength": 0.9}])
    assert len(hypotheses) == 1
    assert hypotheses[0].label == "BPSK"
    assert hypotheses[0].confidence == "HIGH"
