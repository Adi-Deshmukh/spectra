"""
SPECTRA API History Router
Retrieves historical analysis records.
"""

from fastapi import APIRouter, HTTPException
from backend.database.database import get_analysis_history, get_analysis_record_by_id

router = APIRouter(prefix="/api/history", tags=["History"])


@router.get("")
async def fetch_history(limit: int = 50):
    try:
        return {"history": get_analysis_history(limit=limit)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch history: {str(e)}")


@router.get("/{record_id}")
async def fetch_history_item(record_id: int):
    rec = get_analysis_record_by_id(record_id)
    if not rec:
        raise HTTPException(status_code=404, detail="History record not found")
    return rec
