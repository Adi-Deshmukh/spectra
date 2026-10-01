"""Blind/coarse and closed-loop symbol timing helpers."""
from __future__ import annotations
import numpy as np
from typing import Optional


def estimate_timing_offset(iq: np.ndarray, samples_per_symbol: int) -> int:
    if samples_per_symbol <= 0 or len(iq) == 0: return 0
    best_offset=0; best_metric=-np.inf
    for offset in range(samples_per_symbol):
        s=np.asarray(iq)[offset::samples_per_symbol]
        if len(s)==0: continue
        # For a pulse-shaped digital waveform, sample-center energy is a useful
        # coarse phase metric. The closed-loop function below refines it.
        metric=float(np.mean(np.abs(s)**2))
        if metric>best_metric: best_metric=metric;best_offset=offset
    return best_offset


def estimate_symbol_rate(iq: np.ndarray, sample_rate: float|None, modulation_hint: str|None=None, min_sps: int=2, max_sps: int=64)->dict:
    """Estimate integer SPS from envelope periodicity.

    Absolute Rs is reported only when an absolute sample rate is known. With an
    unknown raw-IQ sample rate, SPS remains useful while Rs is explicitly unknown.
    """
    x=np.asarray(iq,dtype=np.complex64); fs=float(sample_rate or 0.0)
    if x.size<256:
        return {"symbol_rate_hz":0.0,"samples_per_symbol":0,"confidence":0.0,"method":"Insufficient samples"}
    env=np.abs(x)**2; env=env-np.mean(env)
    delta=np.abs(np.diff(x)).astype(np.float64)
    delta=delta-np.mean(delta) if len(delta) else delta
    hi=min(int(max_sps),max(2,x.size//32));lo=max(2,int(min_sps))
    scores=[]
    for sps in range(lo,hi+1):
        metrics=[]
        for feature in (env, delta):
            if len(feature)<=sps+2 or float(np.dot(feature,feature))<=1e-12: continue
            a=feature[:-sps];b=feature[sps:]
            den=float(np.sqrt(np.dot(a,a)*np.dot(b,b)))+1e-12
            metrics.append(float(np.dot(a,b)/den))
        corr=max(metrics) if metrics else -1.0
        scores.append((sps,corr))
    scores.sort(key=lambda v:v[1],reverse=True)
    peak_corr=scores[0][1]
    near=[s for s,score in scores if score >= peak_corr-0.03 and score > 0.0]
    best_sps=min(near) if near else scores[0][0]
    best_corr=next(score for s,score in scores if s==best_sps)
    non_harmonic=[score for s,score in scores if s!=best_sps and (s%best_sps)!=0]
    second=max(non_harmonic) if non_harmonic else -1.0
    separation=max(0.0,best_corr-second)
    conf=float(np.clip((best_corr+0.15)/0.8,0,1)*np.clip(0.2+8*separation,0,1)*0.95)
    if conf<0.35:return {"symbol_rate_hz":0.0,"samples_per_symbol":0,"confidence":round(conf,3),"method":"Envelope/transition periodicity (no reliable lock)","candidate_sps":int(best_sps)}
    return {"symbol_rate_hz":float(fs/best_sps) if fs>0 else 0.0,"samples_per_symbol":int(best_sps),"confidence":round(conf,3),"method":"Envelope/transition periodicity (integer-SPS estimate)","candidate_sps":int(best_sps),"sample_domain_only":fs<=0}


def _interp_complex(x: np.ndarray, t: float) -> complex:
    if t<=0: return complex(x[0])
    if t>=len(x)-1: return complex(x[-1])
    i=int(np.floor(t));f=t-i
    return complex(x[i]*(1-f)+x[i+1]*f)


def recover_timing_gardner(iq: np.ndarray, samples_per_symbol: float, *, gain_mu: float=0.015, gain_omega: float=0.0008, max_symbols: int=200000)->tuple[np.ndarray,float]:
    """Gardner-like interpolating timing recovery for >=2 samples/symbol.

    Returns symbol-spaced samples and the mean absolute timing-error metric. It
    is intentionally self contained so the core product remains deployable
    without requiring a GNU Radio runtime.
    """
    x=np.asarray(iq,dtype=np.complex64);omega=float(samples_per_symbol)
    if x.size<32 or omega<2: return sample_symbols(x,max(1,int(round(omega)))),0.0
    t=float(estimate_timing_offset(x,int(round(omega))));out=[];errs=[];count=0
    while t+omega < len(x)-1 and count<max_symbols:
        cur=_interp_complex(x,t);mid=_interp_complex(x,t+omega/2);nxt=_interp_complex(x,t+omega)
        err=float(np.real(np.conj(mid)*(cur-nxt)))
        errs.append(abs(err));out.append(cur)
        omega=float(np.clip(omega+gain_omega*err,0.9*samples_per_symbol,1.1*samples_per_symbol))
        t += omega + gain_mu*err
        count+=1
    return np.asarray(out,dtype=np.complex64),float(np.mean(errs) if errs else 0.0)


def sample_symbols(iq: np.ndarray, samples_per_symbol: int, timing_offset: Optional[int]=None)->np.ndarray:
    if samples_per_symbol<=0 or len(iq)==0:return np.asarray(iq)
    if timing_offset is None:timing_offset=estimate_timing_offset(iq,samples_per_symbol)
    timing_offset=max(0,min(int(timing_offset),samples_per_symbol-1))
    return np.asarray(iq)[timing_offset::samples_per_symbol]
