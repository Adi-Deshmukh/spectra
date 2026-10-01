"""Ground-truth benchmark runner for the receiver building blocks."""
from __future__ import annotations
import argparse,json
import numpy as np
from modules.simulation.tx_chain import SimulationConfig,generate_signal
from modules.dsp.synchronization.timing import estimate_symbol_rate,recover_timing_gardner
from modules.dsp.demodulation import demodulate_signal
from modules.recovery.fec.viterbi import viterbi_decode_half_rate
from modules.recovery.metrics.ber import calculate_ber

def run_case(cfg:SimulationConfig)->dict:
    rx,gt=generate_signal(cfg)
    timing=estimate_symbol_rate(rx,cfg.sample_rate)
    symbols,error=recover_timing_gardner(rx,float(gt["samples_per_symbol"]))
    raw=demodulate_signal(symbols,cfg.modulation)
    result={"modulation":cfg.modulation,"requested_sps":gt["samples_per_symbol"],"estimated_sps":timing.get("samples_per_symbol"),"timing_confidence":timing.get("confidence",0.0),"demod_bits":int(len(raw)),"timing_error":error}
    if cfg.fec.lower().startswith("convolutional"):
        decoded=viterbi_decode_half_rate(raw,terminated=False)
        result["ber_to_source_length"]=calculate_ber(np.asarray(gt["coded_bits"][:len(raw)],dtype=np.uint8),np.asarray(raw[:len(gt["coded_bits"])],dtype=np.uint8)) if len(raw) else None
        result["decoded_bits"]=int(len(decoded))
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--cases",type=int,default=10)
    parser.add_argument("--output",default="data/benchmark.json")
    args=parser.parse_args()
    rows=[]
    mods=["BPSK","QPSK","8PSK","16QAM"]
    for i in range(max(1,args.cases)):
        mod=mods[i%len(mods)]
        cfg=SimulationConfig(modulation=mod,snr_db=12+(i%4)*3,seed=42+i)
        try: rows.append(run_case(cfg))
        except Exception as exc: rows.append({"modulation":mod,"error":str(exc)})
    with open(args.output,"w",encoding="utf-8") as fh: json.dump(rows,fh,indent=2)
    print(json.dumps({"cases":len(rows),"output":args.output},indent=2))

if __name__=="__main__":main()
