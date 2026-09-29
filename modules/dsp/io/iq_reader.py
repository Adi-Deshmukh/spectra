"""SPECTRA raw IQ reader with explicit datatype handling."""

from __future__ import annotations
import numpy as np
from typing import Tuple, Dict, Any, Optional


def parse_iq_file(
    file_bytes: bytes,
    datatype: str = "auto",
    sample_rate_override: Optional[float] = None,
) -> Tuple[np.ndarray, Dict[str, Any]]:
    total_bytes = len(file_bytes)
    if total_bytes == 0:
        raise ValueError("IQ input is empty")

    detected_type = datatype
    confidence = 1.0
    if datatype == "auto":
        # File size alone cannot reliably distinguish IQ dtypes. Provide only
        # a weak suggestion and never pretend it is certain.
        detected_type = "complex64"
        confidence = 0.15

    if detected_type == "complex64":
        if total_bytes % 8:
            raise ValueError("complex64 IQ input size is not divisible by 8 bytes")
        raw = np.frombuffer(file_bytes, dtype=np.complex64)
    elif detected_type == "complex128":
        if total_bytes % 16:
            raise ValueError("complex128 IQ input size is not divisible by 16 bytes")
        raw = np.frombuffer(file_bytes, dtype=np.complex128).astype(np.complex64)
    elif detected_type == "int16":
        vals = np.frombuffer(file_bytes, dtype=np.int16)
        if len(vals) % 2:
            raise ValueError("int16 IQ input must contain I/Q pairs")
        raw = vals[0::2].astype(np.float32) / 32768.0 + 1j * (
            vals[1::2].astype(np.float32) / 32768.0
        )
    elif detected_type == "float32":
        vals = np.frombuffer(file_bytes, dtype=np.float32)
        if len(vals) % 2:
            raise ValueError("float32 IQ input must contain I/Q pairs")
        raw = vals[0::2] + 1j * vals[1::2]
    else:
        raise ValueError(f"Unsupported IQ datatype: {detected_type}")

    fs = float(sample_rate_override) if sample_rate_override and sample_rate_override > 0 else 1_000_000.0
    fs_source = "User Override" if sample_rate_override and sample_rate_override > 0 else "Assumed fallback (1 MS/s; not measured)"
    return raw.astype(np.complex64), {
        "format": "IQ",
        "datatype": detected_type,
        "datatype_confidence": confidence,
        "total_bytes": total_bytes,
        "sample_count": len(raw),
        "sample_rate": fs,
        "sample_rate_source": fs_source,
        "duration_seconds": len(raw) / fs,
        "channels": 2,
        "metadata_source": "User / Format metadata" if sample_rate_override else "Unknown (assumed timing scale)",
    }


# Backward-compatible alias used by the IO package exports.
read_iq = parse_iq_file
