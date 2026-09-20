"""
SPECTRA Explainability Engine ("Why?" Observation Generator)
"""

from typing import Dict, Any, List


def format_evidence_summary(evidence: List[Dict[str, Any]]) -> str:
    lines = []
    for ev in evidence:
        lines.append(f"• {ev.get('source', '')}: {ev.get('observation', '')} (Strength: {ev.get('strength', 0.0):.2f})")
    return "\n".join(lines)
