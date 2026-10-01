"""Root-raised-cosine matched filter."""
from __future__ import annotations
import numpy as np
from scipy.signal import lfilter

def rrc_taps(samples_per_symbol: float, rolloff: float = 0.35, span_symbols: int = 10) -> np.ndarray:
    sps=float(samples_per_symbol); beta=float(np.clip(rolloff,1e-3,0.999)); span=max(4,int(span_symbols))
    n=np.arange(-span*sps/2,span*sps/2+1.0); t=n/sps; h=np.empty_like(t)
    for i,ti in enumerate(t):
        if abs(ti)<1e-12: h[i]=1-beta+4*beta/np.pi
        elif abs(abs(4*beta*ti)-1.0)<1e-10:
            h[i]=beta/np.sqrt(2)*((1+2/np.pi)*np.sin(np.pi/(4*beta))+(1-2/np.pi)*np.cos(np.pi/(4*beta)))
        else:
            den=np.pi*ti*(1-(4*beta*ti)**2)
            h[i]=(np.sin(np.pi*ti*(1-beta))+4*beta*ti*np.cos(np.pi*ti*(1+beta)))/den
    norm=np.sqrt(np.sum(h*h))
    return (h/norm).astype(np.float32) if norm>0 else h.astype(np.float32)

def matched_filter_rrc(samples: np.ndarray, samples_per_symbol: float, rolloff: float=0.35) -> np.ndarray:
    x=np.asarray(samples,dtype=np.complex64)
    if x.size==0 or samples_per_symbol<1.5:return x
    taps=rrc_taps(samples_per_symbol,rolloff)
    return (lfilter(taps,[1.0],x.real)+1j*lfilter(taps,[1.0],x.imag)).astype(np.complex64)
