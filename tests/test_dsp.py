"""
Unit tests for SPECTRA Preprocessing and Spectral Analysis.
"""

import numpy as np
import pytest
from src.preprocessing import remove_dc_offset, normalize_signal, lowpass_filter
from src.spectrum import analyze_freq_domain, estimate_snr
from src.features import extract_signal_features


def test_remove_dc_offset():
    signal = np.array([1.0 + 2.0j, 3.0 + 4.0j], dtype=np.complex64)
    dc_free = remove_dc_offset(signal)
    assert np.isclose(np.mean(dc_free), 0.0, atol=1e-6)


def test_normalize_signal():
    signal = np.array([3.0 + 4.0j, 0.0 + 0.0j], dtype=np.complex64)
    norm = normalize_signal(signal, target_peak=1.0)
    assert np.isclose(np.max(np.abs(norm)), 1.0)


def test_estimate_snr():
    signal = (np.random.randn(1000) + 1j * np.random.randn(1000)).astype(np.complex64)
    snr = estimate_snr(signal)
    assert "snr_db" in snr
    assert isinstance(snr["snr_db"], float)


def test_extract_signal_features():
    signal = (np.random.randn(500) + 1j * np.random.randn(500)).astype(np.complex64)
    feat_vec, report = extract_signal_features(signal, 1000000.0)
    assert len(feat_vec) == 20
    assert "cumulants" in report
