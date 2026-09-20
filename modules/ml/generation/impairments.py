"""
SPECTRA RF Channel Impairments Model
"""

import numpy as np


def add_awgn_noise(signal: np.ndarray, snr_db: float) -> np.ndarray:
    if len(signal) == 0:
        return signal
    sig_power = np.mean(np.abs(signal)**2)
    noise_power = sig_power / (10 ** (snr_db / 10.0))
    noise_std = np.sqrt(noise_power / 2.0)
    noise = (np.random.normal(0, noise_std, len(signal)) + 
             1j * np.random.normal(0, noise_std, len(signal)))
    return (signal + noise).astype(np.complex64)


def apply_cfo_and_phase(signal: np.ndarray, sample_rate: float, freq_offset: float, phase_offset_rad: float) -> np.ndarray:
    if len(signal) == 0 or sample_rate <= 0:
        return signal
    t_axis = np.arange(len(signal)) / sample_rate
    return signal * np.exp(1j * (2 * np.pi * freq_offset * t_axis + phase_offset_rad))
