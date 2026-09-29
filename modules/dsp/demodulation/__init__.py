"""SPECTRA DSP Demodulators."""

import numpy as np
from modules.dsp.demodulation.bpsk import demodulate_bpsk
from modules.dsp.demodulation.qpsk import demodulate_qpsk
from modules.dsp.demodulation.bfsk import demodulate_fsk as demodulate_fsk_legacy
from modules.dsp.demodulation.qam16 import demodulate_16qam

# Backwards-compatible public name used by existing callers/tests.
demodulate_fsk = demodulate_fsk_legacy

try:
    from modules.dsp.demodulation.psk import demodulate_8psk
except ImportError:
    demodulate_8psk = None

try:
    from modules.dsp.demodulation.qam64 import demodulate_64qam
except ImportError:
    demodulate_64qam = None

try:
    from modules.dsp.demodulation.fsk import demodulate_fsk as demodulate_fsk_general
except ImportError:
    demodulate_fsk_general = None


def demodulate_signal(symbols: np.ndarray, modulation: str) -> np.ndarray:
    """Route only to explicitly supported modulation schemes.

    Unknown/unsupported schemes return no bits instead of silently using QPSK.
    """
    mod = modulation.upper().strip()
    if mod in {"", "UNKNOWN", "NONE"}:
        return np.array([], dtype=np.uint8)
    if mod == "BPSK":
        return demodulate_bpsk(symbols)
    if mod == "QPSK":
        return demodulate_qpsk(symbols)
    if mod == "16QAM":
        return demodulate_16qam(symbols)
    if mod == "8PSK" and demodulate_8psk is not None:
        return demodulate_8psk(symbols)
    if mod == "64QAM" and demodulate_64qam is not None:
        return demodulate_64qam(symbols)
    if mod == "2FSK" and demodulate_fsk_general is not None:
        return demodulate_fsk_general(symbols, order=2)
    if mod == "4FSK" and demodulate_fsk_general is not None:
        return demodulate_fsk_general(symbols, order=4)
    if mod == "2FSK":
        return demodulate_fsk_legacy(symbols)
    if mod in {"AM", "FM"}:
        return np.array([], dtype=np.uint8)
    raise ValueError(f"Unsupported modulation for demodulation: {mod}")


__all__ = [
    "demodulate_bpsk",
    "demodulate_qpsk",
    "demodulate_16qam",
    "demodulate_fsk",
    "demodulate_fsk_general",
    "demodulate_8psk",
    "demodulate_64qam",
    "demodulate_signal",
]
