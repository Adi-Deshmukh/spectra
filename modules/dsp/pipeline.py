"""
SPECTRA DSP Ingestion & Processing Pipeline Orchestrator
"""

from typing import Tuple, Dict, Any, Optional
import numpy as np

from modules.dsp.io import parse_iq_file, parse_wav_file, parse_sigmf_meta, reconstruct_iq_from_sigmf
from modules.dsp.preprocessing import remove_dc_offset, normalize_signal
from modules.dsp.spectrum import analyze_freq_domain, compute_spectrogram, compute_constellation, estimate_snr
from modules.dsp.synchronization import recover_carrier, sample_symbols
from modules.dsp.demodulation import demodulate_signal


class DSPPipeline:
    """End-to-end DSP ingestion, preprocessing, spectrum, synchronization and demodulation pipeline."""

    def __init__(self, default_sample_rate: float = 1000000.0):
        self.default_sample_rate = default_sample_rate

    def ingest(
        self,
        file_bytes: bytes,
        filename: str,
        sample_rate_override: Optional[float] = None
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        file_ext = filename.lower().split(".")[-1] if "." in filename else ""
        if file_ext == "wav":
            return parse_wav_file(file_bytes, sample_rate_override)
        elif file_ext in ["meta", "sigmf-meta"]:
            sigmf_info = parse_sigmf_meta(file_bytes)
            return reconstruct_iq_from_sigmf(file_bytes, sigmf_info)
        else:
            return parse_iq_file(file_bytes, "auto", sample_rate_override)

    def preprocess(self, signal: np.ndarray) -> np.ndarray:
        clean = remove_dc_offset(signal)
        return normalize_signal(clean)

    def spectral_analysis(self, signal: np.ndarray, sample_rate: float) -> Dict[str, Any]:
        return {
            "freq_info": analyze_freq_domain(signal, sample_rate),
            "spectrogram": compute_spectrogram(signal, sample_rate),
            "constellation": compute_constellation(signal),
            "snr": estimate_snr(signal)
        }

    def synchronize_and_demodulate(
        self,
        signal: np.ndarray,
        sample_rate: float,
        modulation: str,
        sps: int = 8
    ) -> Tuple[np.ndarray, np.ndarray]:
        synced = recover_carrier(signal, 0.0, 0.0, sample_rate)
        symbols = sample_symbols(synced, samples_per_symbol=sps)
        bits = demodulate_signal(symbols, modulation)
        return symbols, bits
