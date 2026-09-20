"""
SPECTRA STFT Spectrogram Computation
"""

import numpy as np
from scipy import signal as dsp_signal
from typing import Dict, Any


def compute_spectrogram(
    signal: np.ndarray,
    sample_rate: float,
    nperseg: int = 256,
    max_bins: int = 200
) -> Dict[str, Any]:
    if len(signal) == 0:
        return {"time": [], "freq": [], "z_db": []}

    f, t, Zxx = dsp_signal.stft(signal, fs=sample_rate, nperseg=nperseg, return_onesided=False)
    f = np.fft.fftshift(f)
    Zxx = np.fft.fftshift(Zxx, axes=0)
    mag_db = 20 * np.log10(np.abs(Zxx) + 1e-6)

    freq_step = max(1, len(f) // max_bins)
    time_step = max(1, len(t) // max_bins)

    return {
        "time": t[::time_step].tolist(),
        "freq": f[::freq_step].tolist(),
        "z_db": mag_db[::freq_step, ::time_step].tolist()
    }
