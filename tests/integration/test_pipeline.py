"""
Integration tests for SPECTRA end-to-end signal analysis pipeline.
"""

import numpy as np
import pytest
from modules.intelligence import SpectraAnalyzer
from modules.ml.generation import generate_synthetic_rf_signal


def test_end_to_end_analysis():
    sig, gt = generate_synthetic_rf_signal(modulation="QPSK", snr_db=15.0)
    file_bytes = sig.tobytes()

    analyzer = SpectraAnalyzer(model_dir="data/models")
    res = analyzer.analyze_file(file_bytes, "test_qpsk.iq", ground_truth=gt)

    assert res.filename == "test_qpsk.iq"
    assert res.snr_db > 0
    assert len(res.modulation_candidates) > 0
    assert res.top_modulation in ["QPSK", "BPSK", "16QAM", "8PSK", "2FSK", "4FSK", "64QAM", "AM", "FM"]
    assert len(res.evidence_breakdown) > 0
