# DEPENDENCY AUDIT — SPECTRA

**Project:** SIH26147 — SPECTRA Integration  
**Date:** September 19, 2026  

---

## 1. Minimal Python Environment Requirements

- **Python Version**: Python 3.11+ / 3.12 / 3.13 supported.

### Primary Core Dependencies (`pyproject.toml` / `requirements.txt`)

```toml
[project]
name = "spectra"
version = "1.0.0"
description = "Automated .IQ and .WAV Signal Intelligence Platform for SIH26147"
authors = [{ name = "SPECTRA Hackathon Team" }]
requires-python = ">=3.11"

dependencies = [
    # Core DSP & Mathematics
    "numpy>=1.24.0",
    "scipy>=1.10.0",
    
    # Machine Learning & Feature Extraction
    "scikit-learn>=1.2.0",
    "joblib>=1.2.0",
    
    # Backend Framework & Web Server
    "fastapi>=0.100.0",
    "uvicorn[standard]>=0.22.0",
    "pydantic>=2.0.0",
    "python-multipart>=0.0.6",
    
    # Report Generation
    "reportlab>=4.0.0",
    
    # Testing
    "pytest>=7.3.0",
    "httpx>=0.24.0",
]
```

---

## 2. Minimal Node.js Frontend Dependencies (`frontend/package.json`)

```json
{
  "name": "spectra-frontend",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "lint": "oxlint .",
    "preview": "vite preview"
  },
  "dependencies": {
    "axios": "^1.6.8",
    "lucide-react": "^0.364.0",
    "plotly.js-dist-min": "^2.30.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-plotly.js": "^2.6.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.66",
    "@types/react-dom": "^18.2.22",
    "@types/react-plotly.js": "^2.6.3",
    "@vitejs/plugin-react": "^4.2.1",
    "autoprefixer": "^10.4.19",
    "postcss": "^8.4.38",
    "tailwindcss": "^3.4.3",
    "typescript": "^5.2.2",
    "vite": "^5.2.0"
  }
}
```

---

## 3. Dependencies Removed / Avoided

| Dependency | Original Repo | Reason for Removal |
|---|---|---|
| `torch` / PyTorch | SYNAPS | Large footprint (~2GB+), GPU CUDA dependency unnecessary for lightweight RF modulation classification where Scikit-Learn + DSP physical verification achieves high accuracy fast. |
| `pandas` | SYNAPS | Redundant; NumPy arrays and Python dictionaries provide faster, lower-overhead data structures for signal analysis buffers. |
| `matplotlib` | SYNAPS | Replaced on the frontend by interactive WebGL Plotly.js charts. |
