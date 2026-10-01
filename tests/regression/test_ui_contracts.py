"""
SPECTRA Regression Tests: UI Contracts, API Schema & Endpoint Compatibility
Ensures every frontend-facing endpoint returns exact expected schema and eliminates blank screens.
"""

import pytest
import numpy as np
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_root_endpoint():
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["platform"] == "SPECTRA"
    assert data["status"] == "Operational"


def test_model_status_endpoint():
    resp = client.get("/api/model/status")
    assert resp.status_code == 200
    data = resp.json()
    assert "status" in data
    assert "models_loaded" in data
    assert "supported_classes" in data
    assert len(data["supported_classes"]) > 0


def test_model_metrics_endpoint():
    resp = client.get("/api/model/metrics")
    assert resp.status_code == 200
    data = resp.json()
    assert "overall_accuracy" in data
    assert "overall_precision" in data
    assert "overall_recall" in data
    assert "overall_f1" in data
    assert "classes" in data
    assert "confusion_matrix" in data
    if data.get("status") == "evaluated":
        assert len(data["classes"]) == len(data["confusion_matrix"])
    else:
        assert data["confusion_matrix"] == []


def test_demo_signals_endpoints():
    demo_ids = ["QPSK", "BPSK", "16QAM", "2FSK", "PAIRED"]
    for demo_id in demo_ids:
        resp = client.get(f"/api/analyze/demo/{demo_id}")
        assert resp.status_code == 200, f"Demo {demo_id} failed: {resp.text}"
        data = resp.json()
        
        # Verify complete SignalAnalysisReport contract
        assert "metadata" in data
        assert "filename" in data["metadata"]
        assert "format" in data["metadata"]
        assert "datatype" in data["metadata"]
        assert "sample_rate" in data["metadata"]
        assert "duration_seconds" in data["metadata"]
        
        assert "time_domain" in data
        assert "stats" in data["time_domain"]
        assert "chart_data" in data["time_domain"]
        assert "i" in data["time_domain"]["chart_data"]
        assert "q" in data["time_domain"]["chart_data"]
        assert "magnitude" in data["time_domain"]["chart_data"]
        assert "phase" in data["time_domain"]["chart_data"]
        assert "time" in data["time_domain"]["chart_data"]
        
        assert "freq_domain" in data
        assert "characteristics" in data["freq_domain"]
        assert "dominant_frequency_hz" in data["freq_domain"]["characteristics"]
        assert "occupied_bandwidth_hz" in data["freq_domain"]["characteristics"]
        assert "chart_data" in data["freq_domain"]
        assert "psd_freqs" in data["freq_domain"]["chart_data"]
        assert "psd_db" in data["freq_domain"]["chart_data"]
        
        assert "spectrogram" in data
        assert "time" in data["spectrogram"]
        assert "freq" in data["spectrogram"]
        assert "z_db" in data["spectrogram"]
        
        assert "constellation" in data
        assert "raw" in data["constellation"]
        assert "symbol_sampled" in data["constellation"]
        assert "timing" in data["constellation"]
        
        assert "modulation_prediction" in data
        assert "prediction" in data["modulation_prediction"]
        assert "confidence" in data["modulation_prediction"]
        assert "candidates" in data["modulation_prediction"]
        assert "mode_comparisons" in data["modulation_prediction"]
        
        assert "fec_detection" in data
        assert "result" in data["fec_detection"]
        assert "confidence_pct" in data["fec_detection"]
        
        assert "interleaving_detection" in data
        assert "result" in data["interleaving_detection"]
        assert "confidence_pct" in data["interleaving_detection"]
        
        assert "parameter_table" in data
        assert isinstance(data["parameter_table"], list)
        assert len(data["parameter_table"]) > 0


def test_generate_custom_signal():
    payload = {
        "modulation": "QPSK",
        "snr_db": 18.0,
        "fec_scheme": "Convolutional",
        "interleaving_pattern": "16x16 Matrix",
        "sample_rate": 1000000.0,
        "freq_offset": 0.0
    }
    resp = client.post("/api/generate", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["metadata"]["format"] == "IQ"
    assert data["modulation_prediction"]["prediction"] in ["QPSK", "BPSK", "8PSK", "16QAM"]
    assert len(data["time_domain"]["chart_data"]["time"]) > 0
    assert len(data["freq_domain"]["chart_data"]["psd_freqs"]) > 0


def test_analyze_uploaded_iq_file():
    # Generate test complex64 bytes
    samples = (np.random.normal(0, 1, 2048) + 1j * np.random.normal(0, 1, 2048)).astype(np.complex64)
    file_bytes = samples.tobytes()

    files = {"iq_file": ("test_signal.iq", file_bytes, "application/octet-stream")}
    data = {"datatype": "complex64", "sample_rate_override": "1000000.0"}

    resp = client.post("/api/analyze", files=files, data=data)
    assert resp.status_code == 200
    res_dict = resp.json()
    assert res_dict["metadata"]["filename"] == "test_signal.iq"
    assert res_dict["metadata"]["sample_rate"] == 1000000.0
    assert "modulation_prediction" in res_dict
    assert "time_domain" in res_dict


def test_history_endpoint():
    resp = client.get("/api/history")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list) or "history" in data
