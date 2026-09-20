"""
SPECTRA History Service Layer
"""

from typing import List, Dict, Any, Optional
from backend.database.database import (
    get_analysis_history,
    get_analysis_record_by_id,
    save_analysis_record,
)


class HistoryService:
    @staticmethod
    def get_history(limit: int = 50) -> List[Dict[str, Any]]:
        return get_analysis_history(limit=limit)

    @staticmethod
    def get_record(record_id: int) -> Optional[Dict[str, Any]]:
        return get_analysis_record_by_id(record_id)

    @staticmethod
    def record_analysis(**kwargs) -> int:
        return save_analysis_record(**kwargs)
