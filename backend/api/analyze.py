"""
SPECTRA API Analyze Router
Handles IQ/WAV file uploads, demo file analysis triggers, and PDF report downloads.
"""

import time
import os
import json
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Response
from typing import Optional

from modules.intelligence import SpectraAnalyzer
from backend.api.export import generate_pdf_report
from backend.database.database import save_analysis_record

router = APIRouter(prefix="/api/analyze", tags=["Analyze"])
analyzer = SpectraAnalyzer(model_dir="data/models")


@router.post("")
async def analyze_uploaded_file(
    file: UploadFile = File(...),
    sample_rate: Optional[float] = Form(None)
):
    try:
        t0 = time.time()
        file_bytes = await file.read()
        filename = file.filename or "signal.iq"

        res = analyzer.analyze_file(file_bytes, filename, sample_rate)
        elapsed_ms = (time.time() - t0) * 1000.0

        res_dict = res.model_dump()
        res_dict["processing_time_ms"] = elapsed_ms

        # Log into SQLite history
        save_analysis_record(
            filename=filename,
            format_type=res.metadata.file_type,
            sample_rate=res.metadata.sample_rate,
            modulation=res.top_modulation,
            confidence=res.modulation_confidence,
            fec_scheme=res.fec_candidate.get("scheme", "None"),
            interleaving=res.interleaving_candidate.get("pattern", "None"),
            snr_db=res.snr_db,
            processing_time_ms=elapsed_ms,
            report_dict=res_dict
        )

        return res_dict

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/demo/{demo_id}")
async def analyze_demo_signal(demo_id: str):
    try:
        t0 = time.time()
        data_dir = "data/synthetic"
        iq_path = os.path.join(data_dir, f"{demo_id}.iq")
        meta_path = os.path.join(data_dir, f"{demo_id}.json")

        if not os.path.exists(iq_path):
            raise HTTPException(status_code=404, detail=f"Demo signal '{demo_id}' not found.")

        with open(iq_path, "rb") as f:
            file_bytes = f.read()

        gt = None
        if os.path.exists(meta_path):
            with open(meta_path, "r") as f:
                gt = json.load(f)

        res = analyzer.analyze_file(file_bytes, f"{demo_id}.iq", ground_truth=gt)
        elapsed_ms = (time.time() - t0) * 1000.0

        res_dict = res.model_dump()
        res_dict["processing_time_ms"] = elapsed_ms

        return res_dict

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Demo processing failed: {str(e)}")


@router.post("/export-pdf")
async def export_pdf(report_data: dict):
    try:
        pdf_bytes = generate_pdf_report(report_data)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=SPECTRA_Report_{report_data.get('filename', 'signal')}.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")
