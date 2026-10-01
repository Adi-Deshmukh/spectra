"""Leakage-safe modulation model training and evaluation."""
from __future__ import annotations
import argparse, json, os
from typing import Tuple
import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split
from modules.ml.generation.modulation import generate_synthetic_rf_signal, MODULATION_CLASSES
from modules.ml.features.extractor import extract_signal_features
from modules.ml.training.evaluate import evaluate_classifier

def build_dataset(n_samples_per_class:int=40, seed:int=42):
    rng=np.random.default_rng(seed)
    x_iq=[];x_wav=[];x_fused=[];labels=[]
    snrs=(5.0,8.0,12.0,16.0,22.0)
    for mod in MODULATION_CLASSES:
        for i in range(max(1,int(n_samples_per_class))):
            snr=float(snrs[i%len(snrs)])
            np.random.seed(seed+i+len(labels))
            sig,_=generate_synthetic_rf_signal(modulation=mod,snr_db=snr)
            iq_feat,_=extract_signal_features(sig,1_000_000.0)
            # Keep WAV-path augmentation separate so the model does not merely
            # memorize the exact IQ waveform used for the other view.
            noise=(rng.normal(0,0.03,len(sig))+1j*rng.normal(0,0.03,len(sig))).astype(np.complex64)
            wav_feat,_=extract_signal_features((sig+noise).astype(np.complex64),1_000_000.0)
            x_iq.append(iq_feat);x_wav.append(wav_feat);x_fused.append(np.concatenate([iq_feat,wav_feat]));labels.append(mod)
    return np.asarray(x_iq),np.asarray(x_wav),np.asarray(x_fused),np.asarray(labels)

def train_models(model_dir:str="data/models",n_samples_per_class:int=40,seed:int=42,write_metrics:bool=True)->Tuple[HistGradientBoostingClassifier,HistGradientBoostingClassifier,HistGradientBoostingClassifier]:
    os.makedirs(model_dir,exist_ok=True)
    x_iq,x_wav,x_fused,y=build_dataset(n_samples_per_class,seed)
    xtr_iq,xte_iq,ytr,yte=train_test_split(x_iq,y,test_size=0.2,stratify=y,random_state=seed)
    xtr_wav,xte_wav,_,_=train_test_split(x_wav,y,test_size=0.2,stratify=y,random_state=seed)
    xtr_fused,xte_fused,_,_=train_test_split(x_fused,y,test_size=0.2,stratify=y,random_state=seed)
    models=[]
    for train_x,test_x in ((xtr_iq,xte_iq),(xtr_wav,xte_wav),(xtr_fused,xte_fused)):
        m=HistGradientBoostingClassifier(max_iter=180,random_state=seed)
        m.fit(train_x,ytr);models.append(m)
    iq,wav,fused=models
    metrics=evaluate_classifier(fused,xte_fused,yte)
    if write_metrics:
        with open(os.path.join(model_dir,"metrics.json"),"w",encoding="utf-8") as fh:
            json.dump({"status":"evaluated","model":"fused_classifier","seed":seed,"samples":metrics.samples,"accuracy":metrics.accuracy,"precision":metrics.precision,"recall":metrics.recall,"f1":metrics.f1,"classes":metrics.classes,"confusion_matrix":metrics.confusion_matrix},fh,indent=2)
    joblib.dump(iq,os.path.join(model_dir,"iq_classifier.joblib"))
    joblib.dump(wav,os.path.join(model_dir,"wav_classifier.joblib"))
    joblib.dump(fused,os.path.join(model_dir,"fused_classifier.joblib"))
    return iq,wav,fused

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Train/evaluate SPECTRA modulation classifiers")
    parser.add_argument("--model-dir",default="data/models")
    parser.add_argument("--samples-per-class",type=int,default=40)
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--evaluate",action="store_true",help="train with a held-out split and write metrics.json")
    args=parser.parse_args()
    models=train_models(args.model_dir,args.samples_per_class,args.seed,write_metrics=True)
    metrics_path=os.path.join(args.model_dir,"metrics.json")
    print(json.dumps({"status":"ok","metrics_path":metrics_path,"classes":list(models[2].classes_)}))
