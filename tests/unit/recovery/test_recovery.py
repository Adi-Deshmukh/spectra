"""
Unit tests for Recovery, Deinterleaving, FEC, Correlation, and BER Metrics.
"""

import numpy as np
import pytest
from modules.recovery.interleaving import deinterleave_matrix, detect_interleaver_periodicity
from modules.recovery.fec import evaluate_fec_hypothesis, viterbi_decode_half_rate
from modules.recovery.metrics import calculate_ber
from modules.recovery.correlation import find_preamble, correlate_bits, correlate_barker


def test_deinterleave_matrix():
    bits = np.array([0, 1, 0, 1, 1, 0, 1, 0], dtype=np.uint8)
    deint = deinterleave_matrix(bits, rows=2, cols=4)
    assert len(deint) == 8


def test_find_preamble():
    pattern = np.array([1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0], dtype=np.uint8)
    res = find_preamble(pattern)
    assert res["detected"] is True
    assert res["name"] == "1010_ALT"


def test_calculate_ber():
    b1 = np.array([1, 0, 1, 1], dtype=np.uint8)
    b2 = np.array([1, 0, 0, 1], dtype=np.uint8)
    ber = calculate_ber(b1, b2)
    assert ber == 0.25


def test_viterbi_decode():
    encoded = np.array([0, 0, 1, 1, 0, 1, 1, 0], dtype=np.uint8)
    decoded = viterbi_decode_half_rate(encoded)
    assert len(decoded) == 4
