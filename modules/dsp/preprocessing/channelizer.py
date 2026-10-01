"""Narrowband channel extraction for wideband IQ."""
from __future__ import annotations
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly

def channelize(
    samples: np.ndarray,
    sample_rate: float,
    center_frequency_hz: float,
    bandwidth_hz: float,
    *,
    output_oversampling: float = 2.5,
    max_output_rate: float = 2_000_000.0,
) -> tuple[np.ndarray, float, dict]:
    x=np.asarray(samples,dtype=np.complex64)
    fs=float(sample_rate)
    fc=float(center_frequency_hz)
    bw=float(bandwidth_hz)
    if x.size==0 or fs<=0 or bw<=0:
        return x,fs,{"applied":False,"reason":"Insufficient absolute sample-rate/bandwidth information"}
    if abs(fc) <= 0.25*bw and bw >= 0.35*fs:
        return x,fs,{"applied":False,"reason":"Signal already near baseband or too wide for useful channelization"}
    target=min(max(2.2*bw,float(output_oversampling)*bw),max_output_rate,0.8*fs)
    if target>=fs*0.98:
        target=fs
    n=np.arange(len(x),dtype=np.float64)
    translated=x*np.exp(-1j*2*np.pi*fc*n/fs) if abs(fc)>0 else x
    cutoff=min(0.45*fs,0.6*bw+0.2*bw)
    sos=butter(6,min(cutoff/(fs/2),0.98),btype="lowpass",output="sos")
    filtered=(sosfilt(sos,translated.real)+1j*sosfilt(sos,translated.imag)).astype(np.complex64)
    if target < fs*0.999:
        from math import gcd
        a=int(round(target));b=int(round(fs));g=gcd(a,b)
        filtered=resample_poly(filtered,a//g,b//g).astype(np.complex64)
        out_fs=fs*a/b if b else fs
    else:
        out_fs=fs
    return filtered,out_fs,{"applied":True,"input_sample_rate_hz":fs,"output_sample_rate_hz":out_fs,"translated_by_hz":fc,"bandwidth_hz":bw}
