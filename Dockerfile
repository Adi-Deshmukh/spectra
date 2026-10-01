FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1     PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY contracts ./contracts
COPY modules ./modules
COPY backend ./backend
COPY data/models ./data/models

RUN python -m pip install --upgrade pip &&     python -m pip install .

RUN useradd --create-home --uid 10001 spectra &&     mkdir -p /app/data &&     chown -R spectra:spectra /app

USER spectra

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3   CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=3).read()"

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
