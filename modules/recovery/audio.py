"""Analog AM/FM audio recovery from complex baseband."""
from __future__ import annotations
import io
import wave
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly

def _normalize_audio(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    x = x - np.mean(x) if x.size else x
    peak = np.max(np.abs(x)) if x.size else 0.0
    if peak > 0:
        x = 0.98 * x / peak
    return x

def recover_audio(signal: np.ndarray, sample_rate: float, modulation: str, audio_rate: int = 48000, cutoff_hz: float = 15000.0) -> np.ndarray:
    x = np.asarray(signal, dtype=np.complex64)
    fs = float(sample_rate)
    if x.size == 0 or fs <= 0:
        raise ValueError("Absolute sample rate is required for audio recovery.")
    mod = modulation.upper()
    if mod == "FM":
        phase = np.unwrap(np.angle(x))
        audio = np.gradient(phase) * fs / (2.0 * np.pi)
    elif mod == "AM":
        audio = np.abs(x)
    else:
        raise ValueError("Audio recovery currently supports AM and FM signals.")
    nyq = fs / 2.0
    if cutoff_hz < nyq:
        sos = butter(6, min(cutoff_hz / nyq, 0.95), btype="lowpass", output="sos")
        audio = sosfilt(sos, audio)
    audio = _normalize_audio(audio)
    # Resample in one polyphase operation. Limit the output length to prevent
    # accidental multi-hour WAV allocation from a malformed upload.
    max_seconds = 300
    max_in = int(fs * max_seconds)
    audio = audio[:max_in]
    from math import gcd
    g = gcd(int(round(fs)), int(audio_rate))
    up = audio_rate // g
    down = int(round(fs)) // g
    return resample_poly(audio, up, down).astype(np.float32)

def pcm16_wav(audio: np.ndarray, sample_rate: int = 48000) -> bytes:
    pcm = np.clip(np.asarray(audio) * 32767.0, -32768, 32767).astype(np.int16)
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sample_rate)
        w.writeframes(pcm.tobytes())
    return out.getvalue()
