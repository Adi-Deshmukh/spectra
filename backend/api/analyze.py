"""
SPECTRA API Analyze Router
Handles IQ/WAV file uploads, demo file analysis triggers, and PDF report downloads.
"""

import time
import os
import json
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Response
from typing import Optional
from starlette.concurrency import run_in_threadpool

from modules.intelligence import SpectraAnalyzer
from backend.api.export import generate_pdf_report
from backend.database.database import save_analysis_record
from modules.ml.generation import generate_synthetic_rf_signal, save_synthetic_dataset
from modules.recovery.audio import recover_audio, pcm16_wav

router = APIRouter(prefix="/api/analyze", tags=["Analyze"])
MAX_UPLOAD_BYTES = int(os.getenv("SPECTRA_MAX_UPLOAD_MB", "128")) * 1024 * 1024
analyzer = SpectraAnalyzer(model_dir="data/models")

DEMO_MAP = {
    "qpsk": "demo_qpsk_15db",
    "bpsk": "demo_bpsk_12db",
    "16qam": "demo_16qam_20db",
    "2fsk": "demo_2fsk_10db",
    "paired": "demo_qpsk_15db",
}


@router.post("")
async def analyze_uploaded_file(
    file: Optional[UploadFile] = File(None),
    iq_file: Optional[UploadFile] = File(None),
    wav_file: Optional[UploadFile] = File(None),
    sigmf_meta_file: Optional[UploadFile] = File(None),
    datatype: str = Form("auto"),
    sample_rate: Optional[float] = Form(None),
    sample_rate_override: Optional[float] = Form(None)
):
    try:
        t0 = time.time()
        effective_sr = sample_rate_override if sample_rate_override is not None else sample_rate
        
        target_file = iq_file or file or wav_file
        if not target_file:
            raise HTTPException(status_code=400, detail="No signal file was provided for analysis.")

        if target_file.size is not None and target_file.size > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail=f"Signal file exceeds {MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit.")
        file_bytes = await target_file.read()
        if len(file_bytes) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail=f"Signal file exceeds {MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit.")
        filename = target_file.filename or "signal.iq"

        # If SigMF metadata was uploaded alongside data, parse parameters
        sigmf_ground_truth = None
        if sigmf_meta_file:
            try:
                meta_bytes = await sigmf_meta_file.read()
                sigmf_json = json.loads(meta_bytes.decode("utf-8"))
                global_meta = sigmf_json.get("global", {})
                if not effective_sr and "core:sample_rate" in global_meta:
                    effective_sr = float(global_meta["core:sample_rate"])
                if datatype == "auto" and "core:datatype" in global_meta:
                    datatype = str(global_meta["core:datatype"])
                sigmf_ground_truth = {
                    "format": "SigMF",
                    "datatype": datatype,
                    "sample_rate": effective_sr
                }
            except Exception:
                pass

        res = await run_in_threadpool(
            analyzer.analyze_file,
            file_bytes,
            filename,
            effective_sr,
            sigmf_ground_truth,
            datatype,
        )
        elapsed_ms = (time.time() - t0) * 1000.0

        res_dict = res.model_dump()
        res_dict["processing_time_ms"] = elapsed_ms

        # Log into SQLite history
        try:
            save_analysis_record(
                filename=filename,
                format_type=res.metadata.format,
                sample_rate=res.metadata.sample_rate,
                modulation=res.top_modulation,
                confidence=res.modulation_confidence,
                fec_scheme=res.fec_candidate.get("scheme", "None"),
                interleaving=res.interleaving_candidate.get("pattern", "None"),
                snr_db=res.snr_db,
                processing_time_ms=elapsed_ms,
                report_dict=res_dict
            )
        except Exception:
            pass

        return res_dict

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/demo/{demo_id}")
async def analyze_demo_signal(demo_id: str):
    try:
        t0 = time.time()
        data_dir = "data/synthetic"
        clean_id = demo_id.lower().strip()
        mapped_id = DEMO_MAP.get(clean_id, demo_id)

        iq_path = os.path.join(data_dir, f"{mapped_id}.iq")
        meta_path = os.path.join(data_dir, f"{mapped_id}.json")

        if not os.path.exists(iq_path):
            os.makedirs(data_dir, exist_ok=True)
            save_synthetic_dataset(data_dir)

        if os.path.exists(iq_path):
            with open(iq_path, "rb") as f:
                file_bytes = f.read()

            gt = None
            if os.path.exists(meta_path):
                with open(meta_path, "r") as f:
                    gt = json.load(f)

            res = analyzer.analyze_file(file_bytes, f"{mapped_id}.iq", ground_truth=gt)
        else:
            # Generate on the fly
            mod_req = clean_id.upper()
            if mod_req not in ["BPSK", "QPSK", "8PSK", "16QAM", "64QAM", "2FSK", "4FSK", "AM", "FM"]:
                mod_req = "QPSK"
            sig, gt = generate_synthetic_rf_signal(modulation=mod_req, snr_db=15.0)
            file_bytes = sig.tobytes()
            res = analyzer.analyze_file(file_bytes, f"demo_{mod_req.lower()}.iq", ground_truth=gt)

        elapsed_ms = (time.time() - t0) * 1000.0
        res_dict = res.model_dump()
        res_dict["processing_time_ms"] = elapsed_ms
        res_dict["is_demo_signal"] = True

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


@router.post("/recover-audio")
async def recover_audio_endpoint(
    file: UploadFile = File(...),
    modulation: str = Form(...),
    sample_rate: float = Form(...),
    datatype: str = Form("auto"),
):
    """Recover playable mono PCM from an explicitly identified AM/FM recording."""
    try:
        payload = await file.read()
        if len(payload) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail=f"Signal file exceeds {MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit.")
        filename = file.filename or "signal.iq"
        ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
        if ext == "wav":
            from modules.dsp.io import parse_wav_file
            signal, meta = parse_wav_file(payload, sample_rate)
            fs = float(meta["sample_rate"])
        else:
            from modules.dsp.io import parse_iq_file
            signal, meta = parse_iq_file(payload, datatype, sample_rate)
            fs = float(meta["sample_rate"])
        audio = await run_in_threadpool(recover_audio, signal, fs, modulation)
        wav = pcm16_wav(audio, 48000)
        return Response(content=wav, media_type="audio/wav", headers={"Content-Disposition": "attachment; filename=recovered_audio.wav"})
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Audio recovery failed: {e}")
