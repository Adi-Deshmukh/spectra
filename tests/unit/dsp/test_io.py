"""
Unit tests for SPECTRA DSP IO readers.
"""

import numpy as np
import pytest
from modules.dsp.io import parse_iq_file, parse_wav_file, parse_sigmf_meta, reconstruct_iq_from_sigmf


def test_parse_iq_file_complex64():
    sample_iq = (np.random.randn(100) + 1j * np.random.randn(100)).astype(np.complex64)
    file_bytes = sample_iq.tobytes()
    signal, meta = parse_iq_file(file_bytes, datatype="complex64")
    assert len(signal) == 100
    assert meta["datatype"] == "complex64"
    assert meta["channels"] == 2


def test_parse_iq_file_int16():
    i_samples = (np.random.randn(100) * 10000).astype(np.int16)
    q_samples = (np.random.randn(100) * 10000).astype(np.int16)
    interleaved = np.column_stack((i_samples, q_samples)).flatten()
    file_bytes = interleaved.tobytes()
    signal, meta = parse_iq_file(file_bytes, datatype="int16")
    assert len(signal) == 100
    assert meta["datatype"] == "int16"


def test_parse_sigmf_meta():
    meta_bytes = b'{"global": {"core:datatype": "cf32_le", "core:sample_rate": 2000000.0}}'
    parsed = parse_sigmf_meta(meta_bytes)
    assert parsed["datatype"] == "cf32_le"
    assert parsed["sample_rate"] == 2000000.0
