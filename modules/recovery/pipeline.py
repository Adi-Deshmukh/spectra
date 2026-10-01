"""Adaptive bit recovery pipeline with bounded hypothesis expansion and validation."""
from __future__ import annotations
from typing import Dict, Any
import numpy as np

from modules.recovery.bit_alignment import generate_alignment_candidates
from modules.recovery.interleaving.search import generate_interleaver_candidates
from modules.recovery.fec import evaluate_fec_candidates
from modules.recovery.correlation.preamble import find_preamble


def _structure_score(bits: np.ndarray) -> float:
    b=np.asarray(bits,dtype=np.uint8)&1
    if len(b)<16:return 0.0
    p=find_preamble(b)
    pre=float(p.get("peak_correlation",0.0)) if p else 0.0
    return float(max(0.0,min(1.0,pre)))


def process_bits(raw_bits: np.ndarray, *, max_alignment: int=8, max_interleaver: int=24) -> Dict[str,Any]:
    data=np.asarray(raw_bits,dtype=np.uint8)&1
    if len(data)<16:
        return {"alignment":None,"interleaving":[],"fec":{"scheme":"Unknown / Insufficient Evidence"},"correlation":find_preamble(data),"bits":data}
    aligned=generate_alignment_candidates(data,max_offset=max_alignment-1)
    aligned=sorted(aligned,key=lambda x:x["score"],reverse=True)[:max(1,int(max_alignment))]
    best=None; records=[]; best_decoded=None
    for a in aligned:
        inter=generate_interleaver_candidates(a["bits"],max_candidates=max_interleaver)
        # Cheap structural ranking first; FEC is the expensive validator.
        for cand in inter:
            cand["quick_structure_score"]=_structure_score(np.asarray(cand["bits"],dtype=np.uint8))
        inter=sorted(inter,key=lambda z:float(z.get("quick_structure_score",0.0)),reverse=True)[:3]
        for cand in inter:
            fec_bundle=evaluate_fec_candidates(cand["bits"], top_k=4)
            fec=fec_bundle.get("best", {"scheme":"Unknown","confidence":0.0})
            decoded_candidate=np.asarray(fec.get("decoded_bits",[]),dtype=np.uint8) if isinstance(fec.get("decoded_bits"), list) else np.array([],dtype=np.uint8)
            score=0.25*float(a["score"])+0.55*float(fec.get("confidence", fec.get("score", 0.0)))+0.20*float(cand.get("quick_structure_score",0.0))
            fec_summary={k:v for k,v in fec.items() if k!="decoded_bits"}
            fec_candidates=[{k:v for k,v in fc.items() if k!="decoded_bits"} for fc in fec_bundle.get("candidates",[])]
            records.append({"alignment":{"offset":a["offset"],"inverted":a["inverted"]},"interleaver":{k:v for k,v in cand.items() if k not in ("bits",)},"fec":fec_summary,"fec_candidates":fec_candidates,"score":score})
            if best is None or score>best["score"]:
                best={"bits":np.asarray(cand["bits"],dtype=np.uint8),"record":records[-1],"score":score}; best_decoded=decoded_candidate
    corr=find_preamble(best["bits"]) if best else find_preamble(data)
    return {
        "alignment": best["record"]["alignment"] if best else None,
        "interleaving": best["record"]["interleaver"] if best else [],
        "fec": best["record"]["fec"] if best else {"scheme":"Unknown"},
        "correlation": corr,
        "bits": best["bits"] if best else data,
        "decoded_bits": best_decoded if best_decoded is not None else np.array([],dtype=np.uint8),
        "hypotheses": sorted(records,key=lambda x:x["score"],reverse=True)[:10],
    }


class RecoveryPipeline:
    """Compatibility wrapper around the adaptive recovery engine."""
    def process_bits(self, raw_bits: np.ndarray) -> Dict[str, Any]:
        return process_bits(raw_bits)
