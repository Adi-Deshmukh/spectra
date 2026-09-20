"""
SPECTRA SigMF Metadata & Data Reader
"""

import json
import numpy as np
from typing import Dict, Any, Tuple

SIGMF_DTYPE_MAP: Dict[str, Tuple[np.dtype, int, bool]] = {
    "cf32_le": (np.dtype("<f4"), 2, True),
    "cf32_be": (np.dtype(">f4"), 2, True),
    "cf64_le": (np.dtype("<f8"), 2, True),
    "cf64_be": (np.dtype(">f8"), 2, True),
    "ci16_le": (np.dtype("<i2"), 2, True),
    "ci16_be": (np.dtype(">i2"), 2, True),
    "ci8":     (np.dtype("i1"),  2, True),
    "cu8":     (np.dtype("u1"),  2, True),
    "rf32_le": (np.dtype("<f4"), 1, False),
    "ri16_le": (np.dtype("<i2"), 1, False),
}


def parse_sigmf_meta(meta_bytes: bytes) -> Dict[str, Any]:
    try:
        meta = json.loads(meta_bytes.decode("utf-8"))
    except Exception as e:
        raise ValueError(f"Failed to parse SigMF JSON: {e}")

    global_section = meta.get("global", {})
    captures = meta.get("captures", [])

    datatype = global_section.get("core:datatype", None)
    sample_rate = global_section.get("core:sample_rate", None)
    center_freq = captures[0].get("core:frequency") if captures else global_section.get("core:frequency", None)

    return {
        "datatype": datatype,
        "sample_rate": float(sample_rate) if sample_rate else None,
        "center_frequency": float(center_freq) if center_freq else None,
        "raw_global": global_section,
    }


def reconstruct_iq_from_sigmf(data_bytes: bytes, sigmf_meta: Dict[str, Any]) -> Tuple[np.ndarray, Dict[str, Any]]:
    datatype_str = (sigmf_meta.get("datatype") or "cf32_le").lower()
    if datatype_str not in SIGMF_DTYPE_MAP:
        np_dtype, is_complex = np.dtype("<f4"), True
    else:
        np_dtype, _, is_complex = SIGMF_DTYPE_MAP[datatype_str]

    raw = np.frombuffer(data_bytes, dtype=np_dtype)

    if is_complex:
        if len(raw) % 2 != 0:
            raw = raw[:len(raw) - 1]
        i_comp = raw[0::2].astype(np.float32)
        q_comp = raw[1::2].astype(np.float32)

        if np.issubdtype(np_dtype, np.integer):
            max_val = float(np.iinfo(np_dtype).max)
            i_comp /= max_val
            q_comp /= max_val

        complex_signal = i_comp + 1j * q_comp
    else:
        real_data = raw.astype(np.float32)
        complex_signal = real_data + 0j

    num_samples = len(complex_signal)
    sample_rate = sigmf_meta.get("sample_rate") or 1000000.0

    metadata = {
        "format": "SigMF",
        "datatype": datatype_str,
        "sample_count": num_samples,
        "sample_rate": sample_rate,
        "duration_seconds": num_samples / sample_rate,
    }

    return complex_signal.astype(np.complex64), metadata


# Alias
read_sigmf = reconstruct_iq_from_sigmf
