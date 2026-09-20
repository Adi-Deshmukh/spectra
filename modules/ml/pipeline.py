"""
SPECTRA Machine Learning Pipeline
"""

from typing import Dict, Any, Optional
import numpy as np

from modules.ml.features.extractor import extract_signal_features
from modules.ml.models.classifier import ModulationClassifierEngine


class MLPipeline:
    """Orchestrates feature extraction and ML modulation classification."""

    def __init__(self, model_dir: str = "data/models"):
        self.engine = ModulationClassifierEngine(model_dir=model_dir)

    def extract_features(self, signal: np.ndarray, sample_rate: float):
        return extract_signal_features(signal, sample_rate)

    def classify(
        self,
        iq_signal: Optional[np.ndarray],
        wav_signal: Optional[np.ndarray],
        sample_rate: float,
        conservative_confidence: bool = False
    ) -> Dict[str, Any]:
        return self.engine.classify_signal(
            iq_signal=iq_signal,
            wav_signal=wav_signal,
            sample_rate=sample_rate,
            conservative_confidence=conservative_confidence
        )
