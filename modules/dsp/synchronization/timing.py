"""Symbol timing estimation helpers."""

from __future__ import annotations

from typing import Optional
import numpy as np


def estimate_timing_offset(iq: np.ndarray, samples_per_symbol: int) -> int:
    """Pick the best integer sample phase for a known integer SPS."""
    if samples_per_symbol <= 0 or len(iq) == 0:
        return 0
    best_offset = 0
    best_metric = -np.inf
    for offset in range(samples_per_symbol):
        samples = iq[offset::samples_per_symbol]
        if len(samples) == 0:
            continue
        metric = float(np.mean(np.abs(samples) ** 2))
        if metric > best_metric:
            best_metric = metric
            best_offset = offset
    return best_offset


def estimate_symbol_rate(
    iq: np.ndarray,
    sample_rate: float,
    modulation_hint: str | None = None,
    min_sps: int = 2,
    max_sps: int = 64,
) -> dict:
    """Estimate integer samples/symbol from envelope periodicity.

    This is an estimator, not a full timing PLL. It intentionally returns
    unknown when the evidence is weak instead of inventing a symbol rate.
    """
    x = np.asarray(iq, dtype=np.complex64)
    fs = float(sample_rate)
    if x.size < 256 or fs <= 0:
        return {
            "symbol_rate_hz": 0.0,
            "samples_per_symbol": 0,
            "confidence": 0.0,
            "method": "Insufficient samples",
        }

    env = np.abs(x) ** 2
    env = env - np.mean(env)
    energy = float(np.dot(env, env))
    if energy <= 1e-12:
        return {
            "symbol_rate_hz": 0.0,
            "samples_per_symbol": 0,
            "confidence": 0.0,
            "method": "No measurable timing structure",
        }

    max_sps = min(int(max_sps), max(2, x.size // 32))
    scores: list[tuple[int, float]] = []
    for sps in range(max(2, int(min_sps)), max_sps + 1):
        a = env[:-sps]
        b = env[sps:]
        denom = float(np.sqrt(np.dot(a, a) * np.dot(b, b))) + 1e-12
        corr = float(np.dot(a, b) / denom)
        scores.append((sps, corr))

    scores.sort(key=lambda v: v[1], reverse=True)
    best_sps, best_corr = scores[0]
    second_corr = scores[1][1] if len(scores) > 1 else -1.0
    separation = max(0.0, best_corr - second_corr)

    confidence = float(
        np.clip((best_corr + 0.15) / 0.8, 0.0, 1.0)
        * np.clip(0.2 + 8.0 * separation, 0.0, 1.0)
        * 0.95
    )

    if confidence < 0.35:
        return {
            "symbol_rate_hz": 0.0,
            "samples_per_symbol": 0,
            "confidence": round(confidence, 3),
            "method": "Squared-envelope periodicity (no reliable lock)",
            "candidate_sps": int(best_sps),
        }

    return {
        "symbol_rate_hz": float(fs / best_sps),
        "samples_per_symbol": int(best_sps),
        "confidence": round(confidence, 3),
        "method": "Squared-envelope periodicity (integer-SPS estimate)",
        "candidate_sps": int(best_sps),
    }


def sample_symbols(
    iq: np.ndarray,
    samples_per_symbol: int,
    timing_offset: Optional[int] = None,
) -> np.ndarray:
    if samples_per_symbol <= 0 or len(iq) == 0:
        return np.asarray(iq)
    if timing_offset is None:
        timing_offset = estimate_timing_offset(iq, samples_per_symbol)
    timing_offset = max(0, min(int(timing_offset), samples_per_symbol - 1))
    return np.asarray(iq)[timing_offset::samples_per_symbol]
