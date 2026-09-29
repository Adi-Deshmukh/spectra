"""
Unit tests for DSP Synchronization and Demodulation.
"""

import numpy as np
import pytest
from modules.dsp.synchronization import recover_carrier, sample_symbols
from modules.dsp.demodulation import demodulate_bpsk, demodulate_qpsk, demodulate_fsk, demodulate_16qam


def test_carrier_recovery():
    signal = np.ones(100, dtype=np.complex64)
    recovered = recover_carrier(signal, frequency_offset_hz=0.0, phase_offset_degrees=0.0, sampling_frequency_hz=1e6)
    assert len(recovered) == 100


def test_demodulate_bpsk():
    symbols = np.array([1.0 + 0j, -1.0 + 0j], dtype=np.complex64)
    bits = demodulate_bpsk(symbols)
    assert len(bits) == 2
    assert list(bits) == [0, 1]


def test_demodulate_qpsk():
    symbols = np.array([0.7 + 0.7j, -0.7 + 0.7j, -0.7 - 0.7j, 0.7 - 0.7j], dtype=np.complex64)
    bits = demodulate_qpsk(symbols)
    assert len(bits) == 8
    assert np.array_equal(bits[:2], [0, 0])


def test_unknown_modulation_does_not_fall_back_to_qpsk():
    from modules.dsp.demodulation import demodulate_signal
    bits = demodulate_signal(np.array([1 + 1j, -1 - 1j], dtype=np.complex64), "UNKNOWN")
    assert bits.size == 0


def test_unsupported_modulation_is_rejected():
    from modules.dsp.demodulation import demodulate_signal
    with pytest.raises(ValueError):
        demodulate_signal(np.array([1 + 1j], dtype=np.complex64), "16APSK")
