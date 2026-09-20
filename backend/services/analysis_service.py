"""
SPECTRA Analysis Service Layer
"""

from typing import Optional, Dict, Any
from modules.intelligence.analyzer import SpectraAnalyzer
from contracts.analysis import AnalysisResult


class AnalysisService:
    def __init__(self, model_dir: str = "data/models"):
        self.analyzer = SpectraAnalyzer(model_dir=model_dir)

    def analyze(
        self,
        file_bytes: bytes,
        filename: str,
        sample_rate_override: Optional[float] = None,
        ground_truth: Optional[Dict[str, Any]] = None
    ) -> AnalysisResult:
        return self.analyzer.analyze_file(
            file_bytes=file_bytes,
            filename=filename,
            sample_rate_override=sample_rate_override,
            ground_truth=ground_truth
        )
