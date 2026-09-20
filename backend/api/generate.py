"""
SPECTRA API Generate Router
Handles synthetic signal generation and available demo signal listing.
"""

import os
import time
import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from modules.ml.generation import generate_synthetic_rf_signal, save_synthetic_dataset
from modules.intelligence import SpectraAnalyzer

router = APIRouter(prefix="/api/generate", tags=["Generate"])
analyzer = SpectraAnalyzer(model_dir="data/models")


class SyntheticRequest(BaseModel):
    modulation: str = "QPSK"
    snr_db: float = 15.0
    fec_scheme: str = "Convolutional"
    interleaving_pattern: str = "16x16 Matrix"
    sample_rate: float = 1000000.0
    freq_offset: float = 500.0


@router.post("")
async def generate_custom_signal(req: SyntheticRequest):
    try:
        t0 = time.time()
        sig, gt = generate_synthetic_rf_signal(
            modulation=req.modulation,
            snr_db=req.snr_db,
            fec_scheme=req.fec_scheme,
            interleaving_pattern=req.interleaving_pattern,
            sample_rate=req.sample_rate,
            freq_offset=req.freq_offset
        )
        
        file_bytes = sig.astype(np.complex64).tobytes()
        filename = f"synthetic_{req.modulation}_{int(req.snr_db)}dB.iq"
        
        res = analyzer.analyze_file(
            file_bytes=file_bytes,
            filename=filename,
            sample_rate_override=req.sample_rate,
            ground_truth=gt,
            datatype="complex64"
        )
        
        elapsed_ms = (time.time() - t0) * 1000.0
        res_dict = res.model_dump()
        res_dict["processing_time_ms"] = elapsed_ms
        res_dict["is_demo_signal"] = True
        
        return res_dict
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


@router.get("/demos")
async def list_demo_signals():
    data_dir = "data/synthetic"
    if not os.path.exists(data_dir):
        save_synthetic_dataset(data_dir)

    demos = []
    for f in os.listdir(data_dir):
        if f.endswith(".json"):
            demos.append(f.replace(".json", ""))

    return {"demo_signals": sorted(demos)}
