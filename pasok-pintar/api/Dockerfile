# PasokPintar API — Railway deployment (docs/plan/07-DEPLOYMENT.md §3)
FROM python:3.12-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Install deps first for layer caching. prophet>=1.1.5 ships prebuilt cmdstan wheels.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY . .

ENV TZ=Asia/Jakarta

# Migrations on release, then serve.
CMD ["sh", "-c", "uv run alembic upgrade head && uv run uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
