"""
SPECTRA ML Baseline Model Training
"""

import os
import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from typing import List, Tuple
from modules.ml.generation.modulation import generate_synthetic_rf_signal, MODULATION_CLASSES
from modules.ml.features.extractor import extract_signal_features


def train_models(model_dir: str = "data/models", n_samples_per_class: int = 40) -> Tuple[HistGradientBoostingClassifier, HistGradientBoostingClassifier, HistGradientBoostingClassifier]:
    os.makedirs(model_dir, exist_ok=True)
    iq_model_path = os.path.join(model_dir, "iq_classifier.joblib")
    wav_model_path = os.path.join(model_dir, "wav_classifier.joblib")
    fused_model_path = os.path.join(model_dir, "fused_classifier.joblib")

    x_iq, x_wav, x_fused, y_labels = [], [], [], []

    for mod in MODULATION_CLASSES:
        for snr in [8.0, 12.0, 16.0, 22.0]:
            for _ in range(max(1, n_samples_per_class // 4)):
                iq_sig, _ = generate_synthetic_rf_signal(modulation=mod, snr_db=snr)
                iq_feat, _ = extract_signal_features(iq_sig, 1000000.0)

                wav_noise = (np.random.normal(0, 0.05, len(iq_sig)) + 
                             1j * np.random.normal(0, 0.05, len(iq_sig))).astype(np.complex64)
                wav_sig = iq_sig + wav_noise
                wav_feat, _ = extract_signal_features(wav_sig, 1000000.0)

                fused_feat = np.concatenate([iq_feat, wav_feat])

                x_iq.append(iq_feat)
                x_wav.append(wav_feat)
                x_fused.append(fused_feat)
                y_labels.append(mod)

    x_iq = np.array(x_iq)
    x_wav = np.array(x_wav)
    x_fused = np.array(x_fused)
    y_labels = np.array(y_labels)

    iq_model = HistGradientBoostingClassifier(max_iter=100, random_state=42)
    iq_model.fit(x_iq, y_labels)

    wav_model = HistGradientBoostingClassifier(max_iter=100, random_state=42)
    wav_model.fit(x_wav, y_labels)

    fused_model = HistGradientBoostingClassifier(max_iter=100, random_state=42)
    fused_model.fit(x_fused, y_labels)

    joblib.dump(iq_model, iq_model_path)
    joblib.dump(wav_model, wav_model_path)
    joblib.dump(fused_model, fused_model_path)

    return iq_model, wav_model, fused_model
