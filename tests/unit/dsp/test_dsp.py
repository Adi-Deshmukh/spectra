"""
Unit tests for SPECTRA DSP Preprocessing, Spectral Analysis, and Filtering.
"""

import numpy as np
import pytest
from modules.dsp.preprocessing import remove_dc_offset, normalize_signal, lowpass_filter
from modules.dsp.spectrum import analyze_freq_domain, estimate_snr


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


def test_lowpass_filter():
    signal = (np.random.randn(500) + 1j * np.random.randn(500)).astype(np.complex64)
    filtered = lowpass_filter(signal, sample_rate=1e6, cutoff_frequency=100e3)
    assert len(filtered) == 500
