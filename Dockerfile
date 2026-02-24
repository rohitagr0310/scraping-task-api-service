# Shared image for FastAPI app, Celery worker, and Celery Beat.
FROM python:3.11-slim

# System packages
# libpq-dev       → psycopg2 / asyncpg (PostgreSQL C driver)
# build-essential → compiles C extensions (tokenizers, pgvector, numpy)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --upgrade pip

# CPU-only PyTorch — must be installed BEFORE sentence-transformers ─
# --index-url tells pip to get torch from PyTorch's own CPU-only wheel index.
# This installs torch + torchvision + torchaudio, all CPU builds (~180 MB total).
RUN pip install --no-cache-dir \
    torch==2.2.2+cpu \
    --index-url https://download.pytorch.org/whl/cpu

# pip sees the existing torch==2.2.2+cpu and skips it.
COPY pyproject.toml .

COPY README.md .

RUN pip install --no-cache-dir .

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
