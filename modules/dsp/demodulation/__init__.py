"""
SPECTRA DSP Demodulators
"""

import numpy as np
from modules.dsp.demodulation.bpsk import demodulate_bpsk
from modules.dsp.demodulation.qpsk import demodulate_qpsk
from modules.dsp.demodulation.bfsk import demodulate_fsk
from modules.dsp.demodulation.qam16 import demodulate_16qam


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


__all__ = [
    "demodulate_bpsk",
    "demodulate_qpsk",
    "demodulate_fsk",
    "demodulate_16qam",
    "demodulate_signal",
]
