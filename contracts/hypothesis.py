"""
SPECTRA Hypothesis Contract
"""

from typing import List, Dict, Any
from pydantic import BaseModel, Field


class Hypothesis(BaseModel):
    hypothesis_type: str  # "modulation", "fec", "interleaving"
    label: str
    score: float
    confidence: str  # "HIGH", "MEDIUM", "LOW"
    evidence: List[Dict[str, Any]] = Field(default_factory=list)
