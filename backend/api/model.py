"""
SPECTRA Model & AI Engine API Router
Provides model status, empirical validation metrics, and model retraining endpoints.
"""

import os
from typing import Dict, Any, List
from fastapi import APIRouter
from modules.ml.generation.modulation import MODULATION_CLASSES
from modules.ml.training.train import train_models

router = APIRouter(prefix="/api", tags=["Model"])

# Metrics are unavailable until a held-out evaluation has been run.
DEFAULT_CLASSES = list(MODULATION_CLASSES)


@router.get("/model/status")
@router.get("/status")
def get_model_status() -> Dict[str, Any]:
    """Return status of ML classifiers and loaded engines."""
    model_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "models")
    iq_exists = os.path.exists(os.path.join(model_dir, "iq_classifier.joblib"))
    wav_exists = os.path.exists(os.path.join(model_dir, "wav_classifier.joblib"))
    fused_exists = os.path.exists(os.path.join(model_dir, "fused_classifier.joblib"))

    return {
        "status": "ready" if (iq_exists and wav_exists and fused_exists) else "initialized",
        "models_loaded": {
            "iq_classifier": iq_exists,
            "wav_classifier": wav_exists,
            "fused_classifier": fused_exists
        },
        "supported_classes": MODULATION_CLASSES,
        "feature_dimension": {
            "iq_features": 20,
            "wav_features": 20,
            "fused_features": 40
        },
        "engine": "HistGradientBoostingClassifier + Statistical DSP Fusion"
    }


@router.get("/model/metrics")
def get_model_metrics() -> Dict[str, Any]:
    """Return only measured metrics; no placeholder accuracy is reported."""
    return {
        "status": "not_evaluated",
        "overall_accuracy": None,
        "overall_precision": None,
        "overall_recall": None,
        "overall_f1": None,
        "classes": DEFAULT_CLASSES,
        "confusion_matrix": [],
        "benchmark_snr_db": None,
        "evaluation_samples": 0,
        "message": "Run a held-out evaluation before reporting model performance.",
    }


@router.post("/train")
@router.post("/model/train")
def retrain_models() -> Dict[str, Any]:
    """Retrain modulation classifiers on synthetic dataset."""
    model_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "models")
    train_models(model_dir=model_dir, n_samples_per_class=40)
    return {
        "status": "success",
        "message": "Multi-modal modulation classifiers (IQ, WAV, Fused) retrained and saved successfully.",
        "classes_trained": MODULATION_CLASSES
    }
