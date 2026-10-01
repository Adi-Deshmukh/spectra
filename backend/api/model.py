"""
SPECTRA Model & AI Engine API Router
Provides model status, empirical validation metrics, and model retraining endpoints.
"""

import os
import json
from starlette.concurrency import run_in_threadpool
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
    metrics_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "models", "metrics.json")
    if not os.path.exists(metrics_path):
        return {"status":"not_evaluated","overall_accuracy":None,"overall_precision":None,"overall_recall":None,"overall_f1":None,"classes":DEFAULT_CLASSES,"confusion_matrix":[],"evaluation_samples":0,"message":"Run a held-out evaluation before reporting model performance."}
    try:
        with open(metrics_path,"r",encoding="utf-8") as fh:
            m=json.load(fh)
        return {"status":"evaluated","overall_accuracy":m.get("accuracy"),"overall_precision":m.get("precision"),"overall_recall":m.get("recall"),"overall_f1":m.get("f1"),"classes":m.get("classes",DEFAULT_CLASSES),"confusion_matrix":m.get("confusion_matrix",[]),"evaluation_samples":m.get("samples",0),"seed":m.get("seed")}
    except (OSError,ValueError) as exc:
        return {"status":"error","overall_accuracy":None,"overall_precision":None,"overall_recall":None,"overall_f1":None,"classes":DEFAULT_CLASSES,"confusion_matrix":[],"evaluation_samples":0,"message":f"Metrics could not be read: {exc}"}


@router.post("/train")
@router.post("/model/train")
def retrain_models() -> Dict[str, Any]:
    """Retrain modulation classifiers on synthetic dataset."""
    model_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "models")
    train_models(model_dir=model_dir, n_samples_per_class=40, write_metrics=True)
    return {
        "status": "success",
        "message": "Multi-modal modulation classifiers (IQ, WAV, Fused) retrained and saved successfully.",
        "classes_trained": MODULATION_CLASSES
    }
