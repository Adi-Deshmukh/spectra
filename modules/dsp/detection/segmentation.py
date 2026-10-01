"""Robust wideband signal detection and burst segmentation."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class SignalRegion:
    start:int
    end:int
    peak_snr_db:float
    mean_power:float
    confidence:float
    @property
    def length(self)->int:return max(0,self.end-self.start)

def detect_signal_regions(samples:np.ndarray, *, window:int=256, threshold_sigma:float=5.0, min_windows:int=3, merge_gap_windows:int=2, max_regions:int=16)->list[SignalRegion]:
    x=np.asarray(samples)
    if x.size==0:return []
    w=max(16,int(window))
    if x.size<w:return [SignalRegion(0,len(x),0.0,float(np.mean(np.abs(x)**2)),0.2)]
    p=np.abs(x)**2;n=len(p)//w;pw=np.mean(p[:n*w].reshape(n,w),axis=1)
    pw=np.convolve(pw,np.ones(3)/3,mode='same') if len(pw)>2 else pw
    db=10*np.log10(np.maximum(pw,1e-15));med=float(np.median(db));mad=float(np.median(np.abs(db-med)));sigma=max(1.4826*mad,0.1);thr=med+max(3.0,threshold_sigma*sigma)
    mask=db>thr;idx=np.flatnonzero(mask)
    if idx.size==0:return []
    runs=[];s=prev=int(idx[0]);gap=max(0,int(merge_gap_windows));minw=max(1,int(min_windows))
    for v0 in idx[1:]:
        v=int(v0)
        if v-prev>gap:
            if prev-s+1>=minw:runs.append((s,prev+1))
            s=v
        prev=v
    if prev-s+1>=minw:runs.append((s,prev+1))
    out=[]
    for a,b in runs:
        sa=a*w;sb=min(len(x),b*w);pk=float(np.max(db[a:b])-med);conf=float(np.clip((pk-3)/24,0.1,0.99));out.append(SignalRegion(sa,sb,pk,float(np.mean(p[sa:sb])),conf))
    return sorted(out,key=lambda r:(r.peak_snr_db,r.length),reverse=True)[:max(1,int(max_regions))]

def select_primary_region(samples:np.ndarray,**kwargs:object)->SignalRegion|None:
    r=detect_signal_regions(samples,**kwargs);return r[0] if r else None
