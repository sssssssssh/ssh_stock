FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/backend
ENV TZ=Asia/Shanghai

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml requirements.lock requirements-runtime.lock README.md ./
COPY backend ./backend
COPY config ./config
COPY migrations ./migrations
COPY alembic.ini ./

RUN pip install --no-cache-dir -r requirements-runtime.lock

RUN groupadd --system appuser \
    && useradd --system --gid appuser --home-dir /app --no-create-home appuser \
    && chown -R appuser:appuser /app

USER appuser

# Exercise the SDK's lazy import before a worker can claim a sync job.
RUN python -c "import tushare"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
