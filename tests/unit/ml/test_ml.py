"""
Unit tests for Machine Learning feature extraction and synthetic signal generation.
"""

import numpy as np
import pytest
from modules.ml.features import extract_signal_features, compute_cumulants
from modules.ml.generation import generate_synthetic_rf_signal


def test_extract_signal_features():
    signal = (np.random.randn(500) + 1j * np.random.randn(500)).astype(np.complex64)
    feat_vec, report = extract_signal_features(signal, 1000000.0)
    assert len(feat_vec) == 20
    assert "cumulants" in report


def test_compute_cumulants():
    signal = (np.random.randn(200) + 1j * np.random.randn(200)).astype(np.complex64)
    cum = compute_cumulants(signal)
    assert "C40" in cum
    assert "C42" in cum


def test_generate_synthetic_rf_signal():
    sig, gt = generate_synthetic_rf_signal(modulation="BPSK", snr_db=12.0)
    assert len(sig) == 16384
    assert gt["modulation"] == "BPSK"
