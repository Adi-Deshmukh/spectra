"""Ground-truth transmitter/channel simulator used for SPECTRA validation."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from math import gcd
from typing import Any
import numpy as np
from scipy.signal import resample_poly
from modules.dsp.synchronization.rrc import rrc_taps
from modules.recovery.fec.viterbi import convolutional_encode_half_rate

@dataclass(frozen=True)
class SimulationConfig:
    modulation: str = "QPSK"
    sample_rate: float = 1_000_000.0
    symbol_rate: float = 125_000.0
    snr_db: float = 18.0
    fec: str = "None"
    interleaver: str = "None"
    freq_offset_hz: float = 0.0
    phase_offset_rad: float = 0.0
    timing_offset_samples: int = 0
    rolloff: float = 0.35
    frame_bits: int = 1024
    seed: int = 42

def _block_interleave(bits: np.ndarray, rows: int, cols: int) -> np.ndarray:
    n=rows*cols; usable=bits[:len(bits)//n*n]
    if not len(usable): return bits.copy()
    return usable.reshape(-1,rows,cols).transpose(0,2,1).reshape(-1)

def _diagonal_interleave(bits: np.ndarray, rows: int, cols: int) -> np.ndarray:
    n=rows*cols; usable=bits[:len(bits)//n*n]
    if not len(usable): return bits.copy()
    out=[]
    for block in usable.reshape(-1,rows,cols):
        for d in range(rows+cols-1):
            for r in range(rows):
                c=d-r
                if 0<=c<cols: out.append(block[r,c])
    return np.asarray(out,dtype=np.uint8)

def _perm(n:int,seed:int)->np.ndarray:
    s=np.arange(n,dtype=np.uint64)
    x=(s^np.uint64(seed))
    x=(x*np.uint64(6364136223846793005)+np.uint64(1442695040888963407))&np.uint64(0xFFFFFFFFFFFFFFFF)
    return np.argsort(x,kind="stable")

def _pseudo_interleave(bits:np.ndarray,seed:int)->np.ndarray:
    p=_perm(len(bits),seed); return np.asarray(bits,dtype=np.uint8)[p]

def _convolutional_interleave(bits:np.ndarray,branches:int,delay_step:int)->np.ndarray:
    streams=[np.asarray(bits,dtype=np.uint8)[i::branches] for i in range(branches)]
    delayed=[]
    for arm,s in enumerate(streams):
        delay=(branches-1-arm)*delay_step
        delayed.append(np.concatenate([np.zeros(delay,dtype=np.uint8),s]))
    out=[]
    curs=[0]*branches
    while True:
        emitted=False
        for arm,s in enumerate(delayed):
            if curs[arm]<len(s):
                out.append(int(s[curs[arm]]));curs[arm]+=1;emitted=True
        if not emitted:break
    return np.asarray(out,dtype=np.uint8)

def _bits_to_bytes(bits:np.ndarray)->bytes:
    b=np.asarray(bits,dtype=np.uint8)&1
    b=b[:len(b)//8*8]
    return np.packbits(b,bitorder="big").tobytes()

def _bytes_to_bits(data:bytes)->np.ndarray:
    return np.unpackbits(np.frombuffer(data,dtype=np.uint8),bitorder="big").astype(np.uint8)

def _apply_fec(bits:np.ndarray,fec:str,rng:np.random.Generator)->tuple[np.ndarray,np.ndarray]:
    name=fec.strip().lower()
    source=np.asarray(bits,dtype=np.uint8)&1
    if name in ("","none","uncoded"):return source.copy(),source.copy()
    if "convolutional" in name or "viterbi" in name:
        coded=convolutional_encode_half_rate(source,terminate=True)
        return source,coded
    if "reed" in name or name=="rs":
        import reedsolo
        # Use complete RS(255,223) blocks. The source is padded deterministically
        # only for the simulation frame; ground truth retains original length.
        payload_bits=source[:(len(source)//8)*8]
        payload=_bits_to_bytes(payload_bits)
        blocks=max(1,(len(payload)+222)//223)
        payload=payload.ljust(blocks*223,b"\x00")
        codec=reedsolo.RSCodec(32)
        encoded=b"".join(bytes(codec.encode(payload[i:i+223])) for i in range(0,len(payload),223))
        return payload_bits,_bytes_to_bits(encoded)
    if name in ("conv+rs","concatenated","convolutional+rs"):
        inner=convolutional_encode_half_rate(source,terminate=True)
        import reedsolo
        payload=_bits_to_bytes(inner)
        payload=payload[:(len(payload)//8)*8]
        blocks=max(1,(len(payload)+222)//223)
        payload=payload.ljust(blocks*223,b"\x00")
        codec=reedsolo.RSCodec(32)
        encoded=b"".join(bytes(codec.encode(payload[i:i+223])) for i in range(0,len(payload),223))
        return source,_bytes_to_bits(encoded)
    raise ValueError(f"Unsupported simulation FEC: {fec}")

def _map_symbols(bits:np.ndarray,mod:str)->tuple[np.ndarray,int]:
    name=mod.upper(); b=np.asarray(bits,dtype=np.uint8)&1
    if name=="BPSK":
        return (1-2*b[:len(b)].astype(np.int8)).astype(np.complex64),1
    if name=="QPSK":
        n=(len(b)//2)*2;b=b[:n].reshape(-1,2)
        i=1-2*b[:,0].astype(np.int8);q=1-2*b[:,1].astype(np.int8)
        return ((i+1j*q)/np.sqrt(2)).astype(np.complex64),2
    if name=="8PSK":
        n=(len(b)//3)*3;v=b[:n].reshape(-1,3);idx=v[:,0]*4+v[:,1]*2+v[:,2]
        return np.exp(1j*2*np.pi*idx/8).astype(np.complex64),3
    if name in ("16QAM","64QAM"):
        m=16 if name=="16QAM" else 64;k=4 if m==16 else 6;n=(len(b)//k)*k;v=b[:n].reshape(-1,k)
        levels=np.array([-3,-1,1,3]) if m==16 else np.array([-7,-5,-3,-1,1,3,5,7])
        half=k//2
        ii=(v[:,:half]*(2**np.arange(half-1,-1,-1))).sum(1).astype(int)
        qq=(v[:,half:]*(2**np.arange(half-1,-1,-1))).sum(1).astype(int)
        if m==16:
            gray_to_level=np.array([-3,-1,3,1])
            i=gray_to_level[ii]
            q=gray_to_level[qq]
        else:
            gray_to_level=np.array([-7,-5,-1,-3,7,5,1,3])
            i=gray_to_level[ii]
            q=gray_to_level[qq]
        scale=np.sqrt(10 if m==16 else 42)
        return ((i+1j*q)/scale).astype(np.complex64),k
    raise ValueError(f"Unsupported digital modulation: {mod}")

def generate_signal(config:SimulationConfig)->tuple[np.ndarray,dict[str,Any]]:
    rng=np.random.default_rng(config.seed); sps=config.sample_rate/config.symbol_rate
    if abs(sps-round(sps))>1e-9 or sps<2: raise ValueError("SimulationConfig requires an integer SPS >= 2")
    sps_i=int(round(sps))
    original=rng.integers(0,2,config.frame_bits,dtype=np.uint8)
    coded_source,coded=_apply_fec(original,config.fec,rng)
    interleaved=coded.copy(); iname=config.interleaver.lower()
    if "matrix" in iname or "block" in iname:
        interleaved=_block_interleave(coded,16,16)
    elif "diagonal" in iname:
        interleaved=_diagonal_interleave(coded,16,16)
    elif "pseudo" in iname:
        interleaved=_pseudo_interleave(coded,7)
    elif "convolution" in iname:
        interleaved=_convolutional_interleave(coded,8,1)
    symbols,bits_per_symbol=_map_symbols(interleaved,config.modulation)
    pulse=rrc_taps(sps_i,config.rolloff)
    up=np.zeros(len(symbols)*sps_i,dtype=np.complex64);up[::sps_i]=symbols
    tx=(np.convolve(up,pulse,mode="same")).astype(np.complex64)
    if config.timing_offset_samples:
        d=int(config.timing_offset_samples)
        if d>0: tx=np.concatenate([np.zeros(d,dtype=np.complex64),tx])[:len(tx)]
    t=np.arange(len(tx))/config.sample_rate
    tx=tx*np.exp(1j*(2*np.pi*config.freq_offset_hz*t+config.phase_offset_rad))
    p=float(np.mean(np.abs(tx)**2)); noise_std=np.sqrt(p/(10**(config.snr_db/10))/2)
    rx=(tx+(rng.normal(0,noise_std,len(tx))+1j*rng.normal(0,noise_std,len(tx)))).astype(np.complex64)
    gt=asdict(config)
    gt.update({"samples_per_symbol":sps_i,"effective_symbol_rate_hz":config.sample_rate/sps_i,"source_bits":original.tolist(),"coded_bits":coded.tolist(),"interleaved_bits":interleaved.tolist(),"bits_per_symbol":bits_per_symbol})
    return rx,gt
