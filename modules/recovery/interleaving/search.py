"""Adaptive interleaver/deinterleaver hypothesis generation."""
from __future__ import annotations
import numpy as np
from modules.recovery.interleaving.block import deinterleave_matrix
from modules.recovery.interleaving.convolutional import deinterleave_convolutional
from modules.recovery.interleaving.diagonal import deinterleave_diagonal

def _lcg_permutation(n:int, seed:int)->np.ndarray:
    s=np.arange(n,dtype=np.uint64); x=(s ^ np.uint64(seed))
    x=(x*np.uint64(6364136223846793005)+np.uint64(1442695040888963407))&np.uint64(0xFFFFFFFFFFFFFFFF)
    return np.argsort(x,kind="stable")

def pseudo_random_deinterleave(bits:np.ndarray, seed:int)->np.ndarray:
    data=np.asarray(bits,dtype=np.uint8)&1
    if len(data)<2:return data.copy()
    perm=_lcg_permutation(len(data),seed); out=np.empty_like(data); out[perm]=data
    return out

def generate_interleaver_candidates(bits:np.ndarray, *, max_block_side:int=32, max_candidates:int=24)->list[dict]:
    """Generate a balanced bounded set so every required family is represented."""
    data=np.asarray(bits,dtype=np.uint8)&1
    candidates=[{"type":"None","parameters":{},"bits":data.copy(),"score":0.0}]
    def add(t,params,b):
        candidates.append({"type":t,"parameters":params,"bits":np.asarray(b,dtype=np.uint8)&1,"score":0.0})
    # Representative block and diagonal shapes.
    for rows,cols in ((4,4),(8,8),(8,16),(16,16),(16,32),(32,32)):
        if rows<=max_block_side and rows*cols<=len(data):
            add("Block",{"rows":rows,"cols":cols},deinterleave_matrix(data,rows,cols))
            add("Diagonal",{"rows":rows,"cols":cols},deinterleave_diagonal(data,rows,cols))
    # Convolutional commutator family.
    for branches,delay in ((2,1),(4,1),(8,1),(8,2),(16,1)):
        if branches<=len(data):
            add("Convolutional",{"branches":branches,"delay_step":delay},deinterleave_convolutional(data,branches,delay))
    # Deterministic pseudo-random candidates.
    for seed in (1,7,31,127):
        add("Pseudo-Random",{"seed":seed},pseudo_random_deinterleave(data,seed))
    return candidates[:max(1,int(max_candidates))]
