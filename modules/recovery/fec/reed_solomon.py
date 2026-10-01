"""Reed-Solomon decoding adapter with explicit validation."""
from __future__ import annotations
import numpy as np

try:
    from reedsolo import RSCodec, ReedSolomonError
except ImportError:  # optional dependency is checked by the service status
    RSCodec = None
    ReedSolomonError = Exception


def decode_reed_solomon(bits: np.ndarray, nsym: int = 16) -> dict:
    data=np.asarray(bits,dtype=np.uint8)&1
    if len(data)<8*32 or len(data)%8:
        return {"available":RSCodec is not None,"valid":False,"reason":"Need byte-aligned input with at least 32 bytes","corrected_bits":data}
    if RSCodec is None:
        return {"available":False,"valid":False,"reason":"Install reedsolo to enable Reed-Solomon decoding","corrected_bits":data}
    raw=np.packbits(data,bitorder="big").tobytes()
    codec=RSCodec(int(nsym)); corrected=[]; corrections=0
    # Test full-byte stream as consecutive RS codewords. Incomplete tail is kept
    # separate so a partial recording cannot be mistaken for a valid frame.
    step=255
    try:
        for start in range(0,len(raw)-len(raw)%step,step):
            codeword=raw[start:start+step]
            dec=codec.decode(codeword)
            payload=dec[0] if isinstance(dec,tuple) else dec
            corrected.append(bytes(payload))
            corrections += max(0,len(codeword)-len(payload))
        if not corrected:
            return {"available":True,"valid":False,"reason":"No complete RS codeword","corrected_bits":data}
        payload=b"".join(corrected)
        out=np.unpackbits(np.frombuffer(payload,dtype=np.uint8),bitorder="big")
        return {"available":True,"valid":True,"reason":f"RS({step},{step-int(nsym)}) decode succeeded","nsym":int(nsym),"corrected_bytes":corrections,"corrected_bits":out.astype(np.uint8)}
    except ReedSolomonError as exc:
        return {"available":True,"valid":False,"reason":f"RS decode failed: {exc}","corrected_bits":data}
