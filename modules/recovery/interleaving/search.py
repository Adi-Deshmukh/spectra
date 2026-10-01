"""Adaptive deinterleaver hypothesis generation.

No blind interleaver detector is universally reliable. This module therefore
creates bounded, auditable candidates and leaves validation to FEC/frame checks.
"""
from __future__ import annotations
import numpy as np
from modules.recovery.interleaving.block import deinterleave_matrix
from modules.recovery.interleaving.convolutional import deinterleave_convolutional
from modules.recovery.interleaving.diagonal import deinterleave_diagonal


def _lcg_permutation(n:int, seed:int)->np.ndarray:
    state=np.arange(n,dtype=np.uint64)
    x=(state ^ np.uint64(seed))
    x=(x*6364136223846793005+1442695040888963407)&np.uint64(0xFFFFFFFFFFFFFFFF)
    return np.argsort(x,kind="stable")


def pseudo_random_deinterleave(bits:np.ndarray, seed:int)->np.ndarray:
    data=np.asarray(bits,dtype=np.uint8)&1
    if len(data)<2:return data.copy()
    perm=_lcg_permutation(len(data),seed)
    out=np.empty_like(data);out[perm]=data
    return out


def generate_interleaver_candidates(bits:np.ndarray, *, max_block_side:int=32, max_candidates:int=32)->list[dict]:
    data=np.asarray(bits,dtype=np.uint8)&1
    candidates=[{"type":"None","parameters":{},"bits":data.copy(),"score":0.0}]
    for rows in (2,4,8,16,32):
        for cols in (2,4,8,16,32):
            if rows>max_block_side or cols>max_block_side or rows*cols>len(data) or len(data)<rows*cols: continue
            candidates.append({"type":"Block","parameters":{"rows":rows,"cols":cols},"bits":deinterleave_matrix(data,rows,cols),"score":0.0})
            candidates.append({"type":"Diagonal","parameters":{"rows":rows,"cols":cols},"bits":deinterleave_diagonal(data,rows,cols),"score":0.0})
    for branches in (2,4,8,16):
        if branches<=len(data):
            candidates.append({"type":"Convolutional","parameters":{"branches":branches,"delay_step":1},"bits":deinterleave_convolutional(data,branches,1),"score":0.0})
    for seed in (1,7,31,127):
        candidates.append({"type":"Pseudo-Random","parameters":{"seed":seed},"bits":pseudo_random_deinterleave(data,seed),"score":0.0})
    return candidates[:max(1,int(max_candidates))]
