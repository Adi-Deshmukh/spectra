"""Adaptive modulation receiver with cheap-first candidate pruning."""
from __future__ import annotations
from typing import Any
import numpy as np

from modules.dsp.demodulation import demodulate_signal
from modules.dsp.synchronization.carrier import estimate_phase_offset, recover_carrier
from modules.recovery.pipeline import process_bits
from modules.recovery.correlation.preamble import find_preamble

DIGITAL_MODULATIONS={"BPSK","QPSK","8PSK","2FSK","4FSK","16QAM","64QAM"}

def _preamble_score(bits: np.ndarray) -> float:
    if len(bits)<16:return 0.0
    try:
        result=find_preamble(np.asarray(bits,dtype=np.uint8)&1)
        return float(np.clip(result.get("peak_correlation",0.0),0.0,1.0))
    except Exception:
        return 0.0

def choose_beam(candidates:list[dict[str,Any]], max_k:int=3)->list[dict[str,Any]]:
    if not candidates:return []
    ranked=sorted(candidates,key=lambda c:float(c.get("confidence_pct",0.0)),reverse=True)
    best=float(ranked[0].get("confidence_pct",0.0))
    second=float(ranked[1].get("confidence_pct",0.0)) if len(ranked)>1 else 0.0
    if best>=70 and best-second>=25:return ranked[:1]
    if best-second>=15:return ranked[:min(2,max_k)]
    return ranked[:max_k]

def run_modulation_candidates(symbols: np.ndarray, candidates:list[dict[str,Any]], *, sample_rate: float, symbol_rate: float=0.0)->dict:
    selected=choose_beam(candidates)
    quick=[]
    for cand in selected:
        mod=str(cand.get("modulation","UNKNOWN")).upper()
        ml_score=float(cand.get("confidence_pct",0.0))
        if mod not in DIGITAL_MODULATIONS:
            quick.append({"modulation":mod,"ml_score":ml_score,"status":"analog_or_unsupported_digital","raw_bits":np.array([],dtype=np.uint8),"symbols":np.asarray(symbols,dtype=np.complex64),"quick_score":ml_score/100.0})
            continue
        candidate_symbols=np.asarray(symbols,dtype=np.complex64)
        phase=estimate_phase_offset(candidate_symbols,modulation_hint=mod)
        if phase.get("confidence",0.0)>=0.35:
            candidate_symbols=recover_carrier(candidate_symbols,0.0,float(phase.get("offset_degrees",0.0)),max(symbol_rate,1.0))
        try:
            raw=demodulate_signal(candidate_symbols,mod)
        except ValueError as exc:
            quick.append({"modulation":mod,"ml_score":ml_score,"status":str(exc),"raw_bits":np.array([],dtype=np.uint8),"symbols":candidate_symbols,"quick_score":0.0})
            continue
        structure=_preamble_score(raw)
        # Cheap stage: the classifier carries most of the prior; simple bit/frame
        # structure is a secondary discriminator. Expensive interleaver/FEC work
        # happens only for the final one or two candidates below.
        quick_score=0.80*(ml_score/100.0)+0.20*structure
        quick.append({"modulation":mod,"ml_score":ml_score,"status":"quick-tested","raw_bits":raw,"symbols":candidate_symbols,"quick_score":quick_score})

    quick.sort(key=lambda x:float(x.get("quick_score",0.0)),reverse=True)
    survivor_count=1 if len(quick)<=1 else (2 if quick[0]["quick_score"]-quick[1]["quick_score"]<0.12 else 1)
    survivors=quick[:survivor_count]
    results=[]
    for item in survivors:
        raw=np.asarray(item.get("raw_bits",np.array([],dtype=np.uint8)),dtype=np.uint8)
        recovery=process_bits(raw,max_alignment=2,max_interleaver=8) if len(raw)>=64 else None
        rec_score=0.0
        if recovery:
            fec=recovery.get("fec",{})
            rec_score=max(float(fec.get("confidence",0.0)),float(fec.get("score",0.0)))
            rec_score=max(rec_score,_preamble_score(np.asarray(recovery.get("bits",raw),dtype=np.uint8)))
        total=0.55*float(item.get("quick_score",0.0))+0.45*rec_score
        results.append({**item,"recovery":recovery,"score":total,"status":"validated" if recovery and rec_score>0 else item.get("status","tested")})
    if not results:
        results=quick
    results.sort(key=lambda x:float(x.get("score",x.get("quick_score",0.0))),reverse=True)
    best=results[0] if results else {"modulation":"UNKNOWN","score":0.0,"raw_bits":np.array([],dtype=np.uint8),"symbols":np.asarray(symbols,dtype=np.complex64),"recovery":None}
    return {
        "tested_candidates":[{k:v for k,v in r.items() if k not in ("raw_bits","symbols","recovery")} for r in quick],
        "validated_candidates":[{k:v for k,v in r.items() if k not in ("raw_bits","symbols","recovery")} for r in results],
        "best":best,
        "beam_size":len(selected),
        "survivor_count":len(survivors),
    }
