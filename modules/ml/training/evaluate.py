"""Hold-out evaluation helpers for modulation classifiers."""

from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support


@dataclass
class EvaluationResult:
    accuracy: float
    precision: float
    recall: float
    f1: float
    classes: list[str]
    confusion_matrix: list[list[float]]
    samples: int


def evaluate_classifier(model, x_test: np.ndarray, y_test: np.ndarray) -> EvaluationResult:
    predictions = model.predict(x_test)
    labels = [str(x) for x in model.classes_]
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_test,
        predictions,
        labels=model.classes_,
        average="weighted",
        zero_division=0,
    )
    cm = confusion_matrix(
        y_test,
        predictions,
        labels=model.classes_,
        normalize="true",
    ) * 100.0
    return EvaluationResult(
        accuracy=float(accuracy_score(y_test, predictions) * 100.0),
        precision=float(precision * 100.0),
        recall=float(recall * 100.0),
        f1=float(f1 * 100.0),
        classes=labels,
        confusion_matrix=cm.round(2).tolist(),
        samples=int(len(y_test)),
    )
