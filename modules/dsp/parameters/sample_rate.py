"""Sample-rate provenance helpers."""

from __future__ import annotations


def describe_sample_rate(
    sample_rate: float | None,
    source: str | None,
    *,
    explicit_override: bool = False,
) -> dict:
    if explicit_override and sample_rate and sample_rate > 0:
        return {"value_hz": float(sample_rate), "status": "known", "source": "user override"}
    if sample_rate and sample_rate > 0 and source and not any(
        marker in source.lower() for marker in ("default", "unknown", "heuristic", "assumed")
    ):
        return {"value_hz": float(sample_rate), "status": "known", "source": source}
    return {"value_hz": None, "status": "unknown", "source": source or "unknown"}
