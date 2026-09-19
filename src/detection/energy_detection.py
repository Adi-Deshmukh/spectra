"""
SPECTRA Energy Detection & Signal Segmentation
"""

import numpy as np


def calculate_signal_power(samples: np.ndarray) -> np.ndarray:
    if samples.size == 0:
        return np.array([], dtype=np.float32)
    return np.abs(samples) ** 2


def calculate_average_power(samples: np.ndarray) -> float:
    power = calculate_signal_power(samples)
    return float(np.mean(power)) if power.size > 0 else 0.0


def calculate_energy(samples: np.ndarray) -> float:
    power = calculate_signal_power(samples)
    return float(np.sum(power)) if power.size > 0 else 0.0


def detect_energy(samples: np.ndarray, threshold: float) -> np.ndarray:
    power = calculate_signal_power(samples)
    return power > threshold


def detect_by_average_power(samples: np.ndarray, threshold_factor: float = 1.0) -> np.ndarray:
    avg_power = calculate_average_power(samples)
    return detect_energy(samples, avg_power * threshold_factor)
