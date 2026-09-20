# Codebase Bug Review & Fixes Report

## Summary
- **Number of errors fixed:** 5
- **Number of items flagged (not changed):** 6

---

## Fixed Errors

### 1. Missing Test Path in Pytest Build Configuration
- **File:** `pyproject.toml`
- **Line:** 37
- **What was wrong:** Pytest configuration lacked `pythonpath = ["."]`.
- **Why it was an error:** When running `pytest` directly from the repository root, test collection failed with `ModuleNotFoundError: No module named 'src'` across all test files (`test_dsp.py`, `test_io.py`, `test_pipeline.py`, `test_sync_demod.py`), breaking test suite execution.
- **Change:**
```diff
 [tool.pytest.ini_options]
 testpaths = ["tests"]
 python_files = "test_*.py"
+pythonpath = ["."]
```

---

### 2. SigMF Parser Unhandled NoneType Datatype Crash
- **File:** `src/io/sigmf_parser.py`
- **Line:** 45
- **What was wrong:** `reconstruct_iq_from_sigmf` evaluated `sigmf_meta.get("datatype", "cf32_le").lower()`.
- **Why it was an error:** When `sigmf_meta` contains `{"datatype": None}` (which is returned by `parse_sigmf_meta()` whenever `core:datatype` is omitted in the global section), `.get("datatype", "cf32_le")` yields `None`. Calling `.lower()` on `None` caused a fatal runtime exception: `AttributeError: 'NoneType' object has no attribute 'lower'`.
- **Change:**
```diff
-    datatype_str = sigmf_meta.get("datatype", "cf32_le").lower()
+    datatype_str = (sigmf_meta.get("datatype") or "cf32_le").lower()
```

---

### 3. FSK Demodulator Empty Axis Padding Crash on Edge Case
- **File:** `src/demodulation/demodulators.py`
- **Line:** 38
- **What was wrong:** `demodulate_fsk` only checked for `len(symbols) == 0`. When passed a single symbol (`len(symbols) == 1`), `np.diff(np.unwrap(phase))` produced an empty array of length 0.
- **Why it was an error:** Calling `np.pad(bits, (0, 1), mode="edge")` on an empty array raised a runtime exception: `ValueError: can't extend empty axis 0 using modes other than 'constant' or 'empty'`.
- **Change:**
```diff
     symbols = np.asarray(symbols)
-    if len(symbols) == 0:
-        return np.array([], dtype=np.uint8)
+    if len(symbols) <= 1:
+        return np.zeros(len(symbols), dtype=np.uint8)
     phase = np.angle(symbols)
```

---

### 4. Frequency Domain Analysis Out-of-Bounds Indexing
- **File:** `src/spectrum/spectrum.py`
- **Line:** 37
- **What was wrong:** In `analyze_freq_domain()`, `high_idx = np.searchsorted(cum_power, 0.995)` was used directly to index `psd_freqs[high_idx]`.
- **Why it was an error:** `np.searchsorted` can return `len(cum_power)` (which equals `len(psd_freqs)`) if the threshold is greater than or equal to all cumulative power values or due to floating point accumulation. Directly indexing `psd_freqs[high_idx]` raised `IndexError: index ... is out of bounds for axis 0 with size ...`.
- **Change:**
```diff
         cum_power = np.cumsum(psd_vals) / total_power
-        low_idx = np.searchsorted(cum_power, 0.005)
-        high_idx = np.searchsorted(cum_power, 0.995)
+        low_idx = min(int(np.searchsorted(cum_power, 0.005)), len(psd_freqs) - 1)
+        high_idx = min(int(np.searchsorted(cum_power, 0.995)), len(psd_freqs) - 1)
         occupied_bw = float(abs(psd_freqs[high_idx] - psd_freqs[low_idx]))
```

---

### 5. Frontend API PDF Export Route and History Response Unwrapping
- **File:** `frontend/src/services/api.ts`
- **Lines:** 57, 80
- **What was wrong:**
  1. `exportReportPDF()` issued a POST request to `${API_BASE}/export/pdf`, but the backend route in `backend/api/analyze.py` is registered as `@router.post("/export-pdf")` under the `/api/analyze` router prefix, making the actual route `/api/analyze/export-pdf`.
  2. `fetchAnalysisHistory()` returned `res.json()` directly without unwrapping. The backend `/api/history` endpoint returns an object dictionary `{"history": [...]}`.
- **Why it was an error:**
  1. PDF export requests failed with HTTP 404 Not Found.
  2. Callers in `DashboardPage.tsx` and `HistoryPage.tsx` attempt to call `.filter()`, `.reduce()`, and `.slice()` on the returned value, causing a fatal runtime exception: `TypeError: records.filter is not a function`.
- **Change:**
```diff
 export async function fetchAnalysisHistory(): Promise<HistoryRecord[]> {
   const res = await fetch(`${API_BASE}/history`);
   if (!res.ok) throw new Error('Failed to fetch analysis history.');
-  return res.json();
+  const data = await res.json();
+  return Array.isArray(data) ? data : (data.history || []);
 }
```
```diff
 export async function exportReportPDF(reportData: SignalAnalysisReport): Promise<Blob> {
-  const res = await fetch(`${API_BASE}/export/pdf`, {
+  const res = await fetch(`${API_BASE}/analyze/export-pdf`, {
     method: 'POST',
```

---

## Flagged, not changed

1. **`src/io/iq_parser.py` (lines 22-29): Dead Code in Datatype Auto-Detection**
   - **Reason for doubt:** The condition `elif total_bytes % 16 == 0: detected_type = "complex128"` is placed after `if total_bytes % 8 == 0: detected_type = "complex64"`. Because any integer divisible by 16 is also divisible by 8, this branch is unreachable. However, distinguishing `complex64` from `complex128` without metadata or a heuristic threshold requires a domain-level design decision.

2. **`src/fec/fec.py` (lines 21-42): Mock XOR Viterbi Decoder**
   - **Reason for doubt:** `viterbi_decode_half_rate` uses a simplified parity XOR (`p1 ^ p2`) marked explicitly as `# For fast mock/demonstration, decode 1 bit per 2 encoded bits`. Replacing this with a true rate-1/2 K=7 trellis state-machine (branch metric, path metric, traceback) requires either a substantial architectural algorithm implementation or third-party DSP library integration.

3. **`src/synchronization/carrier_recovery.py` and `src/analysis/analyzer.py` (lines 72-76, 170): Hardcoded Frequency/Phase Offsets & Missing Costas Loop**
   - **Reason for doubt:** `analyzer.py` calls `recover_carrier()` with `frequency_offset_hz=0.0` and `phase_offset_degrees=0.0` and reports `"carrier_sync": "Costas Loop Active"`. However, no Costas tracking loop feedback implementation exists in `carrier_recovery.py`. Implementing frequency acquisition and phase-locked loop synchronization is an architectural feature addition.

4. **`frontend/src/services/api.ts` & `frontend/src/pages/AnalyzePage.tsx` vs `backend/api/analyze.py` & `src/contracts/schemas.py`: Schema Contract Discrepancy**
   - **Reason for doubt:** The frontend sends `iq_file` and `wav_file` and expects a `SignalAnalysisReport` object structure (`modulation_prediction.prediction`, `parameter_table`, `explainability_evidence`), whereas the backend expects `file` and returns `AnalysisResult` (`top_modulation`, `fec_candidate`, etc.). Resolving whether the backend adapts to the legacy frontend structure or the frontend migrates to `AnalysisResult` is an architectural design decision.

5. **`frontend/src/services/api.ts` (lines 68, 74) & `frontend/src/pages/DatasetPage.tsx` (line 44): Unimplemented Backend Endpoints**
   - **Reason for doubt:** The frontend requests `/api/model/status`, `/api/model/metrics`, and `POST /api/train`. None of these routers or endpoints exist on the FastAPI backend. Implementing them requires defining the API schema, metric computation logic, and training background tasks.

6. **`data/models/*.joblib`: Scikit-Learn Model Version Serialization Warning**
   - **Reason for doubt:** Pre-trained classifier models were serialized with scikit-learn version 1.9.0 while the runtime environment uses 1.7.2, producing an `InconsistentVersionWarning`. Retraining and updating the binary model files requires executing an offline ML training run.

---

## Verification

1. **Automated Unit & Integration Test Suite (`pytest`)**:
   - Ran `pytest` from the root directory.
   - Result: All 12 tests in `test_dsp.py`, `test_io.py`, `test_pipeline.py`, and `test_sync_demod.py` passed in 1.61s (`12 passed in 1.61s`).

2. **Demodulation Edge Case Verification**:
   - Ran direct Python execution with single-symbol and empty arrays:
     `demodulate_fsk(np.array([]))` -> `[]`
     `demodulate_fsk(np.array([1+0j]))` -> `[0]`
   - Result: Exited cleanly with code 0 without raising `ValueError`.

3. **SigMF Datatype Fallback Verification**:
   - Ran `reconstruct_iq_from_sigmf(b'1234', {'datatype': None})`.
   - Result: Defaulted safely to `cf32_le` without raising `AttributeError`.

4. **Backend Server Import & Initialization**:
   - Ran `python -c "import backend.main"`.
   - Result: Backend module imported and initialized database/app cleanly with exit code 0.

5. **Frontend Build**:
   - Attempted `npm run build` in `frontend/`.
   - Result: Could not run because `node_modules` is not installed in the workspace (`tsc` not found).
