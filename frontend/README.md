# SPECTRA Frontend

React + Vite analyst dashboard for SPECTRA.

## Development

```bash
npm ci
npm run dev
```

The frontend uses VITE_API_BASE_URL to select the backend base URL. Example:

```bash
VITE_API_BASE_URL=http://localhost:8000 npm run dev
```

## Production

```bash
npm ci
npm run build
```

The production container is built with frontend/Dockerfile and served by Nginx. Configure VITE_API_BASE_URL at image build time.

The dashboard is designed to distinguish known metadata, estimates and unknown values and exposes the analysis pipeline as an analyst-facing stage rail.
