"""
SPECTRA Master Backend API Application Entry Point
FastAPI + Uvicorn Application Server
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api import analyze_router, generate_router, history_router, export_router, model_router
from backend.database.database import init_db
from modules.ml.generation import save_synthetic_dataset

@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    if os.getenv("SPECTRA_GENERATE_DEMOS", "0") == "1":
        save_synthetic_dataset(DATA_DIR)
    yield


app = FastAPI(
    title="SPECTRA — Signal Intelligence Platform",
    description="Automated Analysis of .IQ and .WAV Files for NTRO (SIH 2026 Problem Statement 26147)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("SPECTRA_CORS_ORIGINS", "http://localhost:5173").split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze_router)
app.include_router(generate_router)
app.include_router(history_router)
app.include_router(export_router)
app.include_router(model_router)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "synthetic")


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "spectra-api"}


@app.get("/")
def root():
    return {
        "platform": "SPECTRA",
        "description": "Automated Analysis of .IQ and .WAV Files with Explainable AI & Physical DSP Evidence",
        "organization": "National Technical Research Organisation (NTRO)",
        "sih_problem_statement": "SIH26147",
        "status": "Operational"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
