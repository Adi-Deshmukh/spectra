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


def test_low_snr_fallback_to_unknown():
    import numpy as np
    from modules.intelligence import SpectraAnalyzer
    analyzer = SpectraAnalyzer(model_dir="data/models")
    # Pure noise
    noise = (np.random.randn(2048) + 1j * np.random.randn(2048)).astype(np.complex64)
    res = analyzer.analyze_file(noise.tobytes(), "noise.iq")
    if res.snr_db < -3.0:
        assert res.top_modulation == "UNKNOWN"
        assert res.modulation_confidence <= 20.0
        reasons = [e["observation"] for e in res.evidence_breakdown]
        assert any("detection floor" in r or "SNR" in r for r in reasons)


def test_pdf_report_with_graphics():
    from backend.api.export import generate_pdf_report
    from modules.intelligence import SpectraAnalyzer
    from modules.ml.generation import generate_synthetic_rf_signal
    analyzer = SpectraAnalyzer(model_dir="data/models")
    sig, gt = generate_synthetic_rf_signal("QPSK", snr_db=15.0)
    res = analyzer.analyze_file(sig.tobytes(), "test_qpsk.iq", ground_truth=gt)
    pdf = generate_pdf_report(res.model_dump())
    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 20000

