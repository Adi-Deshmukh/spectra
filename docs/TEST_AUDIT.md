# SPECTRA — Test Suite Inventory & Coverage Audit

**Pytest Execution Command**: `python -m pytest -v`  
**Total Tests**: 12  
**Passing Tests**: 12  
**Failing Tests**: 0  
**Warnings**: 3 (Scikit-Learn model unpickling version discrepancy)  
**Execution Time**: 4.85 seconds  

---

## 1. Test Suite Breakdown

### File 1: `tests/test_dsp.py`
- `test_remove_dc_offset` (`PASSED`): Verifies mean subtraction on a complex array with DC bias `1.0 + 2.0j`.
- `test_normalize_signal` (`PASSED`): Verifies max absolute magnitude scaling to target level `1.0`.
- `test_estimate_snr` (`PASSED`): Verifies M2M4 + spectral noise floor SNR estimation returns reasonable dB value for synthetic signal.
- `test_extract_signal_features` (`PASSED`): Verifies 20D feature vector length (`20`) and dictionary key structure.

### File 2: `tests/test_io.py`
- `test_parse_iq_file_complex64` (`PASSED`): Verifies raw complex64 binary parsing and shape metadata.
- `test_parse_iq_file_int16` (`PASSED`): Verifies int16 interleaved IQ parsing, scale normalization, and complex array reconstruction.
- `test_parse_sigmf_meta` (`PASSED`): Verifies parsing of SigMF JSON metadata payload string.

### File 3: `tests/test_pipeline.py`
- `test_end_to_end_analysis` (`PASSED`): Verifies end-to-end execution of `SpectraAnalyzer.analyze_file()` on generated synthetic QPSK signal. Checks returned `AnalysisResult` fields.

### File 4: `tests/test_sync_demod.py`
- `test_carrier_recovery` (`PASSED`): Verifies phase and frequency offset rotation math.
- `test_demodulate_qpsk` (`PASSED`): Verifies QPSK symbol slicing logic against known constellation points.
- `test_deinterleave_matrix` (`PASSED`): Verifies row-write / column-read bit deinterleaving transposition.
- `test_find_preamble` (`PASSED`): Verifies Barker preamble cross-correlation detection.

---

## 2. Uncovered Critical Paths & Missing Tests

| Subsystem / Path | Status | Missing Test Coverage |
|---|---|---|
| **FastAPI Endpoints** | `[UNTESTED]` | No `TestClient` tests for `/api/analyze`, `/api/generate`, `/api/history`. |
| **SQLite History DB** | `[UNTESTED]` | No tests for `save_analysis_record` or `get_analysis_history`. |
| **Lowpass Filter & Resampler** | `[UNTESTED]` | No tests for `lowpass_filter()` or `resample_signal()`. |
| **SigMF Binary Payload Reconstruction** | `[UNTESTED]` | `test_io.py` only tests JSON metadata parser, not `reconstruct_iq_from_sigmf()`. |
| **PDF Report Exporter** | `[UNTESTED]` | No tests for ReportLab PDF compilation `generate_pdf_report()`. |
| **Viterbi Decoder** | `[UNTESTED]` | Test suite does not verify FEC error correction capability (partly because implementation is a mock). |
| **Frontend UI** | `[UNTESTED]` | No React unit tests or end-to-end Playwright/Cypress tests. |
