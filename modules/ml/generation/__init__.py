"""
SPECTRA Synthetic Signal Generation
"""

from modules.ml.generation.modulation import generate_synthetic_rf_signal, MODULATION_CLASSES
from modules.ml.generation.impairments import add_awgn_noise, apply_cfo_and_phase
from modules.ml.generation.corpus import save_synthetic_dataset

__all__ = [
    "generate_synthetic_rf_signal",
    "MODULATION_CLASSES",
    "add_awgn_noise",
    "apply_cfo_and_phase",
    "save_synthetic_dataset",
]
