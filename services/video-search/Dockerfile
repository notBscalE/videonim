ARG REGISTRY=
FROM ${REGISTRY}python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_INDEX_URL=https://pypi.org/simple/ UV_NO_CONFIG=1 UV_PROJECT_ENVIRONMENT=/app/.venv

WORKDIR /repo
COPY pyproject.toml uv.lock ./
COPY services/video-search/pyproject.toml services/video-search/pyproject.toml
COPY services/video-search/src services/video-search/src

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --package videonim-video-search --no-dev --frozen --no-editable

# ── Runtime ────────────────────────────────────────────────────────────────────
FROM ${REGISTRY}python:3.12-slim AS runtime

ENV PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

COPY --from=builder /app/.venv /app/.venv

RUN useradd --create-home --uid 10001 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8003
CMD ["uvicorn", "video_search.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8003"]
