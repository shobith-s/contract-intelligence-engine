FROM node:22-slim AS frontend-builder
WORKDIR /frontend
COPY frontend/package.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Install dependencies first for Docker layer caching
COPY pyproject.toml uv.lock README.md ./
COPY src/ src/
COPY --from=frontend-builder /src/contract_engine/api/static/ src/contract_engine/api/static/
RUN uv sync --frozen --no-dev

# Non-root runtime user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["uv", "run", "--no-sync", "uvicorn", "contract_engine.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
