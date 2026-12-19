# builder paketleri kurar, son imaja sadece hazır .venv ve uygulama kodu girer.
FROM python:3.14-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /bin/uv
WORKDIR /app
# Önce sadece bağımlılıklar, kod değişince bu katman önbellekten gelir
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-cache --no-dev --group docker

FROM python:3.14-slim
WORKDIR /app
RUN useradd --create-home --uid 10001 appuser \
    && mkdir data && chown appuser:appuser data
COPY --from=builder /app/.venv ./.venv
COPY src ./src
RUN chmod -R a+rX src   # appuser okuyabilsin

# CI commit kimliğini build-arg olarak veriyor
ARG GIT_SHA=unknown
ENV GIT_SHA=${GIT_SHA} \
    APP_ENV=production \
    DATABASE_PATH=/app/data/events.db \
    PATH="/app/.venv/bin:${PATH}" \
    PYTHONPATH=/app/src \
    PYTHONUNBUFFERED=1

USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--threads", "4", "etkinlik:create_app()"]
