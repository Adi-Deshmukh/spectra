"""
SPECTRA Symbol Demodulators
Slicers for BPSK, QPSK, BFSK, 16QAM.
"""

import numpy as np


def demodulate_bpsk(symbols: np.ndarray) -> np.ndarray:
    """BPSK demodulator: Real >= 0 -> 0, Real < 0 -> 1"""
    symbols = np.asarray(symbols)
    if len(symbols) == 0:
        return np.array([], dtype=np.uint8)
    return np.where(symbols.real >= 0, 0, 1).astype(np.uint8)


def demodulate_qpsk(symbols: np.ndarray) -> np.ndarray:
    """QPSK Gray demodulator: (+I, +Q) -> 00, (-I, +Q) -> 10, (-I, -Q) -> 11, (+I, -Q) -> 01"""
    symbols = np.asarray(symbols)
    if len(symbols) == 0:
        return np.array([], dtype=np.uint8)
    bits = []
    for s in symbols:
        if s.real >= 0 and s.imag >= 0:
            bits.extend([0, 0])
        elif s.real < 0 and s.imag >= 0:
            bits.extend([1, 0])
        elif s.real < 0 and s.imag < 0:
            bits.extend([1, 1])
        else:
            bits.extend([0, 1])
    return np.array(bits, dtype=np.uint8)


def demodulate_fsk(symbols: np.ndarray) -> np.ndarray:
    """BFSK demodulator based on phase derivative / inst frequency sign."""
    symbols = np.asarray(symbols)
    if len(symbols) <= 1:
        return np.zeros(len(symbols), dtype=np.uint8)
    phase = np.angle(symbols)
    d_phase = np.diff(np.unwrap(phase))
    bits = np.where(d_phase >= 0, 0, 1).astype(np.uint8)
    return np.pad(bits, (0, 1), mode="edge")


def demodulate_16qam(symbols: np.ndarray) -> np.ndarray:
    """16QAM Gray demodulator."""
    symbols = np.asarray(symbols, dtype=np.complex128)
    if len(symbols) == 0:
        return np.array([], dtype=np.uint8)

    rms = np.sqrt(np.mean(np.abs(symbols) ** 2))
    norm_sig = symbols / rms if rms > 1e-12 else symbols

    levels = np.array([-3 / np.sqrt(10), -1 / np.sqrt(10), 1 / np.sqrt(10), 3 / np.sqrt(10)])
    gray_bits = {0: (0, 0), 1: (0, 1), 2: (1, 1), 3: (1, 0)}

    bits = []
    for s in norm_sig:
        i_idx = int(np.argmin(np.abs(s.real - levels)))
        q_idx = int(np.argmin(np.abs(s.imag - levels)))
        bits.extend(gray_bits[i_idx])
        bits.extend(gray_bits[q_idx])

    return np.array(bits, dtype=np.uint8)


def demodulate_signal(symbols: np.ndarray, modulation: str) -> np.ndarray:
    """Generic demodulation router."""
    mod_upper = modulation.upper().strip()
    if "QPSK" in mod_upper:
        return demodulate_qpsk(symbols)
    elif "BPSK" in mod_upper:
        return demodulate_bpsk(symbols)
    elif "FSK" in mod_upper:
        return demodulate_fsk(symbols)
    elif "16QAM" in mod_upper or "QAM" in mod_upper:
        return demodulate_16qam(symbols)
    else:
        return demodulate_qpsk(symbols)
