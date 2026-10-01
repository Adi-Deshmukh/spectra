"""Final payload interpretation helpers."""
from __future__ import annotations
import numpy as np

def bits_to_bytes(bits:np.ndarray)->bytes:
    b=np.asarray(bits,dtype=np.uint8)&1
    return np.packbits(b[:len(b)//8*8],bitorder="big").tobytes()

def inspect_payload(bits:np.ndarray)->dict:
    raw=bits_to_bytes(bits)
    if not raw:return {"available":False,"byte_count":0,"preview":""}
    printable=sum(32<=x<127 or x in (9,10,13) for x in raw)/len(raw)
    text=""
    if printable>=0.75:
        try:text=raw.decode("utf-8")
        except UnicodeDecodeError:text=raw.decode("latin-1",errors="replace")
    return {
        "available":True,
        "byte_count":len(raw),
        "printable_ratio":round(printable,3),
        "format":"UTF-8/text" if text else "binary",
        "preview":text[:512] if text else raw[:64].hex(" "),
    }
