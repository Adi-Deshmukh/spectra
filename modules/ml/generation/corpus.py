"""
SPECTRA Synthetic Signal Dataset Synthesizer
"""

import os
import json
import numpy as np
from scipy.io import wavfile
from typing import List
from modules.ml.generation.modulation import generate_synthetic_rf_signal


def save_synthetic_dataset(data_dir: str) -> List[str]:
    os.makedirs(data_dir, exist_ok=True)
    sample_signals = [
        ("QPSK", 15.0, "Convolutional", "16x16 Matrix"),
        ("BPSK", 12.0, "None", "None"),
        ("16QAM", 20.0, "Reed-Solomon", "8x32 Block"),
        ("2FSK", 10.0, "Convolutional", "None"),
        ("8PSK", 18.0, "LDPC", "16x16 Matrix"),
        ("64QAM", 22.0, "BCH", "Helical"),
        ("4FSK", 14.0, "Convolutional", "None"),
        ("AM", 25.0, "None", "None"),
        ("FM", 20.0, "None", "None")
    ]

    generated_files = []
    for mod, snr, fec, interleaver in sample_signals:
        sig, gt = generate_synthetic_rf_signal(
            modulation=mod,
            num_samples=16384,
            sample_rate=1000000.0,
            snr_db=snr,
            fec_scheme=fec,
            interleaving_pattern=interleaver
        )

        base_name = f"demo_{mod.lower()}_{int(snr)}db"
        iq_path = os.path.join(data_dir, f"{base_name}.iq")
        wav_path = os.path.join(data_dir, f"{base_name}.wav")
        meta_path = os.path.join(data_dir, f"{base_name}.json")

        sig.tofile(iq_path)

        i_int16 = np.clip(sig.real * 32767.0, -32768, 32767).astype(np.int16)
        q_int16 = np.clip(sig.imag * 32767.0, -32768, 32767).astype(np.int16)
        stereo_int16 = np.column_stack((i_int16, q_int16))
        wavfile.write(wav_path, 1000000, stereo_int16)

        gt["iq_file"] = iq_path
        gt["wav_file"] = wav_path
        with open(meta_path, "w") as f:
            json.dump(gt, f, indent=2)

        generated_files.append(base_name)

    return generated_files
