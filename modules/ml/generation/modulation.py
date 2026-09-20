"""
SPECTRA Synthetic Modulation Signal Generator
"""

import numpy as np
from typing import Tuple, Dict, Any

MODULATION_CLASSES = ["BPSK", "QPSK", "8PSK", "2FSK", "4FSK", "16QAM", "64QAM", "AM", "FM"]


def generate_synthetic_rf_signal(
    modulation: str = "QPSK",
    num_samples: int = 16384,
    sample_rate: float = 1000000.0,
    snr_db: float = 15.0,
    fec_scheme: str = "Convolutional",
    interleaving_pattern: str = "16x16 Matrix",
    freq_offset: float = 500.0,
    phase_offset_rad: float = 0.2
) -> Tuple[np.ndarray, Dict[str, Any]]:
    if modulation not in MODULATION_CLASSES:
        modulation = "QPSK"

    sps = 8
    num_symbols = num_samples // sps

    if modulation == "BPSK":
        bits = np.random.randint(0, 2, num_symbols)
        symbols = 2 * bits - 1 + 0j
    elif modulation == "QPSK":
        bits_i = np.random.randint(0, 2, num_symbols)
        bits_q = np.random.randint(0, 2, num_symbols)
        symbols = (2 * bits_i - 1 + 1j * (2 * bits_q - 1)) / np.sqrt(2)
    elif modulation == "8PSK":
        angles = (2 * np.pi / 8.0) * np.random.randint(0, 8, num_symbols)
        symbols = np.exp(1j * angles)
    elif modulation == "16QAM":
        i_syms = np.random.choice([-3, -1, 1, 3], num_symbols)
        q_syms = np.random.choice([-3, -1, 1, 3], num_symbols)
        symbols = (i_syms + 1j * q_syms) / np.sqrt(10)
    elif modulation == "64QAM":
        i_syms = np.random.choice([-7, -5, -3, -1, 1, 3, 5, 7], num_symbols)
        q_syms = np.random.choice([-7, -5, -3, -1, 1, 3, 5, 7], num_symbols)
        symbols = (i_syms + 1j * q_syms) / np.sqrt(42)
    elif modulation == "2FSK":
        bits = np.random.randint(0, 2, num_samples)
        freq_dev = 20000.0
        m = 2 * bits - 1
        phase = 2 * np.pi * np.cumsum(m * freq_dev / sample_rate)
        symbols = np.exp(1j * phase)[:num_symbols * sps]
        sps = 1
    elif modulation == "4FSK":
        sym_idx = np.random.randint(0, 4, num_samples)
        freq_devs = np.array([-30000, -10000, 10000, 30000])
        m = freq_devs[sym_idx]
        phase = 2 * np.pi * np.cumsum(m / sample_rate)
        symbols = np.exp(1j * phase)[:num_symbols * sps]
        sps = 1
    elif modulation == "AM":
        t = np.arange(num_samples) / sample_rate
        audio_mod = 0.5 * np.sin(2 * np.pi * 1000 * t) + 0.3 * np.cos(2 * np.pi * 2500 * t)
        carrier = (1.0 + 0.8 * audio_mod) + 0j
        symbols = carrier
        sps = 1
    elif modulation == "FM":
        t = np.arange(num_samples) / sample_rate
        audio_mod = np.sin(2 * np.pi * 1000 * t)
        phase = 2 * np.pi * 50000.0 * np.cumsum(audio_mod) / sample_rate
        symbols = np.exp(1j * phase)
        sps = 1

    if sps > 1:
        oversampled = np.zeros(num_symbols * sps, dtype=np.complex64)
        oversampled[::sps] = symbols
        pulse_shape = np.ones(sps, dtype=np.float32) / np.sqrt(sps)
        tx_signal = np.convolve(oversampled, pulse_shape, mode='same')
    else:
        tx_signal = symbols

    if len(tx_signal) < num_samples:
        tx_signal = np.pad(tx_signal, (0, num_samples - len(tx_signal)))
    else:
        tx_signal = tx_signal[:num_samples]

    t_axis = np.arange(len(tx_signal)) / sample_rate
    tx_signal = tx_signal * np.exp(1j * (2 * np.pi * freq_offset * t_axis + phase_offset_rad))

    sig_power = np.mean(np.abs(tx_signal)**2)
    noise_power = sig_power / (10 ** (snr_db / 10.0))
    noise_std = np.sqrt(noise_power / 2.0)
    noise = (np.random.normal(0, noise_std, len(tx_signal)) + 
             1j * np.random.normal(0, noise_std, len(tx_signal)))

    rx_signal = (tx_signal + noise).astype(np.complex64)

    ground_truth = {
        "modulation": modulation,
        "fec": fec_scheme,
        "interleaving": interleaving_pattern,
        "sampling_rate": sample_rate,
        "snr_db": snr_db,
        "frequency_offset_hz": freq_offset,
        "phase_offset_rad": phase_offset_rad,
        "sample_count": len(rx_signal),
        "duration_seconds": len(rx_signal) / sample_rate
    }

    return rx_signal, ground_truth
