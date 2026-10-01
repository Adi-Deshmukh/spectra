"""Bounded FEC hypothesis testing.
Automatic blind FEC identification is inherently profile-dependent. This module
therefore tries inexpensive, parameterized candidates where the format permits,
and returns 'profile required' when decoder configuration is not inferable.
"""
from __future__ import annotations
import numpy as np
from modules.recovery.fec.convolutional import evaluate_fec_hypothesis
from modules.recovery.fec.reed_solomon import decode_reed_solomon

def evaluate_fec_candidates(bits: np.ndarray, *, max_rs_nsym: tuple[int,...]=(8,16,32,64), top_k:int=6) -> dict:
    data=np.asarray(bits,dtype=np.uint8)&1
    candidates=[{**evaluate_fec_hypothesis(data), "family":"Convolutional"}]
    if len(data)%8==0 and len(data)>=255*8:
        for nsym in max_rs_nsym:
            try:
                res=decode_reed_solomon(data,nsym=nsym)
            except Exception as exc:
                res={"valid":False,"available":False,"reason":str(exc)}
            score=1.0 if res.get("valid") else 0.0
            candidates.append({"scheme":f"Reed-Solomon(nsym={nsym})","family":"Reed-Solomon","confidence":score,"decoder_valid":bool(res.get("valid")),"reason":res.get("reason",""),"decoded_bits":res.get("corrected_bits",np.array([],dtype=np.uint8)).tolist() if res.get("valid") else [],"score":score})
    candidates.append({"scheme":"LDPC","family":"LDPC","confidence":0.0,"decoder_valid":False,"reason":"Parity-check matrix/profile required for blind decoding","score":0.0})
    candidates.append({"scheme":"Concatenated","family":"Concatenated","confidence":0.0,"decoder_valid":False,"reason":"Component code/profile required","score":0.0})
    def score(c):
        return float(c.get("score",c.get("confidence",0.0))) + (0.05 if c.get("decoder_valid") else 0.0)
    candidates=sorted(candidates,key=score,reverse=True)[:max(1,int(top_k))]
    best=candidates[0] if candidates else {"scheme":"Unknown","confidence":0.0}
    return {"best":best,"candidates":candidates}
