"""Bit/word/frame alignment utilities."""
from __future__ import annotations
import numpy as np


def align_bitstream(bits: np.ndarray, word_length: int = 8) -> np.ndarray:
    data=np.asarray(bits,dtype=np.uint8)&1
    if data.size==0 or word_length<=0:return data
    return data[:(len(data)//word_length)*word_length]


def _byte_structure_score(bits: np.ndarray) -> float:
    if len(bits)<64:return 0.0
    b=bits[:len(bits)//8*8].reshape(-1,8)
    vals=np.packbits(b,axis=1,bitorder="big").ravel()
    # Printable-byte density is only a weak prior; protocol data can be binary.
    printable=float(np.mean((vals>=32)&(vals<=126)))
    zero=float(np.mean(vals==0))
    return float(0.7*printable+0.3*(1.0-abs(zero-0.05)))


def generate_alignment_candidates(bits: np.ndarray, *, max_offset: int=7)->list[dict]:
    data=np.asarray(bits,dtype=np.uint8)&1
    if data.size<16:return []
    out=[]
    for polarity in (0,1):
        base=data if polarity==0 else 1-data
        for off in range(min(max_offset+1,len(base))):
            aligned=base[off:]
            score=_byte_structure_score(aligned)
            out.append({"offset":off,"inverted":bool(polarity),"score":score,"bits":aligned})
    out.sort(key=lambda x:x["score"],reverse=True)
    return out
