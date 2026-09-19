"""
Unit tests for Synchronization, Demodulation, FEC, and Correlation.
"""

import numpy as np
import pytest
from src.synchronization import recover_carrier, sample_symbols
from src.demodulation import demodulate_bpsk, demodulate_qpsk
from src.interleaving import deinterleave_matrix, detect_interleaver_periodicity
from src.fec import calculate_ber, evaluate_fec_hypothesis
from src.correlation import find_preamble


def test_carrier_recovery():
    signal = np.ones(100, dtype=np.complex64)
    recovered = recover_carrier(signal, frequency_offset_hz=0.0, phase_offset_degrees=0.0, sampling_frequency_hz=1e6)
    assert len(recovered) == 100


def test_demodulate_qpsk():
    symbols = np.array([0.7 + 0.7j, -0.7 + 0.7j, -0.7 - 0.7j, 0.7 - 0.7j], dtype=np.complex64)
    bits = demodulate_qpsk(symbols)
    assert len(bits) == 8
    assert np.array_equal(bits[:2], [0, 0])


def test_deinterleave_matrix():
    bits = np.array([0, 1, 0, 1, 1, 0, 1, 0], dtype=np.uint8)
    deint = deinterleave_matrix(bits, rows=2, cols=4)
    assert len(deint) == 8


def test_find_preamble():
    pattern = np.array([1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0], dtype=np.uint8)
    res = find_preamble(pattern)
    assert res["detected"] is True
    assert res["name"] == "1010_ALT"
