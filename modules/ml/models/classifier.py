"""
SPECTRA Multi-Modal Modulation Classification & Evidence Verification Engine
Combines ML prediction with physical DSP evidence validation.
"""

import os
import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from typing import Dict, Any, List, Optional
from modules.ml.features.extractor import extract_signal_features
from modules.ml.generation.modulation import MODULATION_CLASSES


class ModulationClassifierEngine:
    def __init__(self, model_dir: str):
        self.model_dir = model_dir
        os.makedirs(model_dir, exist_ok=True)
        self.iq_model_path = os.path.join(model_dir, "iq_classifier.joblib")
        self.wav_model_path = os.path.join(model_dir, "wav_classifier.joblib")
        self.fused_model_path = os.path.join(model_dir, "fused_classifier.joblib")

        self.iq_model: Optional[HistGradientBoostingClassifier] = None
        self.wav_model: Optional[HistGradientBoostingClassifier] = None
        self.fused_model: Optional[HistGradientBoostingClassifier] = None

        self.classes = MODULATION_CLASSES
        self.is_trained = False
        self._load_or_train_baseline()

    def _load_or_train_baseline(self):
        if (os.path.exists(self.iq_model_path) and 
            os.path.exists(self.wav_model_path) and 
            os.path.exists(self.fused_model_path)):
            try:
                self.iq_model = joblib.load(self.iq_model_path)
                self.wav_model = joblib.load(self.wav_model_path)
                self.fused_model = joblib.load(self.fused_model_path)
                self.is_trained = True
                return
            except Exception:
                # A stale/incompatible serialized model must not trigger an
                # expensive training job during an API request.
                self.iq_model = self.wav_model = self.fused_model = None

        if os.getenv("SPECTRA_AUTO_TRAIN", "0") == "1":
            self.train_baseline_models()

    def train_baseline_models(self, n_samples_per_class: int = 40):
        from modules.ml.training.train import train_models
        self.iq_model, self.wav_model, self.fused_model = train_models(self.model_dir, n_samples_per_class)
        self.is_trained = True

    def classify_signal(
        self,
        iq_signal: Optional[np.ndarray],
        wav_signal: Optional[np.ndarray],
        sample_rate: float,
        conservative_confidence: bool = False,
    ) -> Dict[str, Any]:
        if not self.is_trained:
            return self._rule_based_classification(iq_signal, wav_signal, sample_rate)

        iq_feat = None
        wav_feat = None
        mode = "IQ Only"

        if iq_signal is not None:
            iq_feat, _ = extract_signal_features(iq_signal, sample_rate)

        if wav_signal is not None:
            wav_feat, _ = extract_signal_features(wav_signal, sample_rate)

        if iq_signal is not None and wav_signal is not None:
            mode = "Paired IQ + WAV Fusion"
        elif iq_signal is not None:
            mode = "IQ Only"
        else:
            mode = "WAV Only"

        iq_preds = self._predict_single_model(self.iq_model, iq_feat, conservative_confidence) if iq_feat is not None else None
        wav_preds = self._predict_single_model(self.wav_model, wav_feat, conservative_confidence) if wav_feat is not None else None
        
        fused_preds = None
        if iq_feat is not None and wav_feat is not None:
            fused_vec = np.concatenate([iq_feat, wav_feat])
            fused_preds = self._predict_single_model(self.fused_model, fused_vec, conservative_confidence)

        if mode == "Paired IQ + WAV Fusion" and fused_preds is not None:
            primary = fused_preds
        elif iq_preds is not None:
            primary = iq_preds
        else:
            primary = wav_preds

        return {
            "mode": mode,
            "prediction": primary["top_prediction"],
            "confidence": primary["confidence_pct"],
            "candidates": primary["top_candidates"],
            "mode_comparisons": {
                "iq_only": iq_preds["top_prediction"] + f" ({iq_preds['confidence_pct']}%)" if iq_preds else "N/A",
                "wav_only": wav_preds["top_prediction"] + f" ({wav_preds['confidence_pct']}%)" if wav_preds else "N/A",
                "fused": fused_preds["top_prediction"] + f" ({fused_preds['confidence_pct']}%)" if fused_preds else "N/A"
            }
        }


    def _rule_based_classification(self, iq_signal: Optional[np.ndarray], wav_signal: Optional[np.ndarray], sample_rate: float) -> Dict[str, Any]:
        """Deterministic fallback used when ML artifacts are unavailable."""
        signal = iq_signal if iq_signal is not None else wav_signal
        if signal is None or len(signal) == 0:
            return {"mode": "DSP only", "prediction": "UNKNOWN", "confidence": 0.0, "candidates": []}
        x = np.asarray(signal, dtype=np.complex64)
        mag = np.abs(x)
        mag_cv = float(np.std(mag) / (np.mean(mag) + 1e-12))
        phase = np.unwrap(np.angle(x + 1e-12))
        inst = np.diff(phase) * float(sample_rate) / (2.0 * np.pi) if len(x) > 1 and sample_rate > 0 else np.array([])
        freq_std = float(np.std(inst)) if inst.size else 0.0
        candidates = {name: 0.0 for name in self.classes}
        if mag_cv < 0.08 and freq_std > max(50.0, float(sample_rate) * 0.0005):
            candidates["2FSK"] = 0.75
            candidates["4FSK"] = 0.15
        elif mag_cv < 0.12:
            candidates["QPSK"] = 0.40
            candidates["BPSK"] = 0.30
            candidates["8PSK"] = 0.20
            candidates["2FSK"] = 0.10
        elif mag_cv > 0.35:
            candidates["16QAM"] = 0.40
            candidates["64QAM"] = 0.30
            candidates["AM"] = 0.20
            candidates["FM"] = 0.10
        else:
            candidates["QPSK"] = 0.25
            candidates["16QAM"] = 0.20
            candidates["2FSK"] = 0.20
            candidates["BPSK"] = 0.15
            candidates["8PSK"] = 0.10
            candidates["4FSK"] = 0.10
        ranked = sorted(candidates.items(), key=lambda kv: kv[1], reverse=True)
        total = sum(v for _, v in ranked) or 1.0
        top = [{"modulation": k, "confidence_pct": round(100*v/total, 1)} for k,v in ranked[:3]]
        return {"mode": "DSP fallback (ML unavailable)", "prediction": top[0]["modulation"], "confidence": top[0]["confidence_pct"], "candidates": top, "mode_comparisons": {"iq_only": "DSP fallback", "wav_only": "DSP fallback", "fused": "DSP fallback"}}

    def _predict_single_model(self, model: HistGradientBoostingClassifier, feat: np.ndarray, conservative: bool) -> Dict[str, Any]:
        probs = model.predict_proba([feat])[0]
        class_order = model.classes_

        if conservative:
            probs = np.power(np.clip(probs, 1e-12, 1.0), 1.0 / 3.0)
            probs = probs / np.sum(probs)
            probs = 0.70 * probs + (0.30 / len(probs))
        
        top_idx = np.argsort(probs)[::-1]
        top_candidates = []
        for idx in top_idx[:3]:
            top_candidates.append({
                "modulation": str(class_order[idx]),
                "confidence_pct": round(float(probs[idx]) * 100.0, 1)
            })

        return {
            "top_prediction": top_candidates[0]["modulation"],
            "confidence_pct": top_candidates[0]["confidence_pct"],
            "top_candidates": top_candidates
        }
