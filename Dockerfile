# Çok aşamalı imaj: builder paketleri kurar, runtime sadece venv ve kodu alır.
# Yerelde, CI'da ve Render'da aynı imaj çalışıyor.
ARG PYTHON_VERSION=3.12

FROM python:${PYTHON_VERSION}-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PATH="/opt/venv/bin:${PATH}"
WORKDIR /app

FROM base AS builder
RUN python -m venv /opt/venv
# Önce bağımlılıklar, kod değişince bu katman önbellekten gelir
COPY requirements.txt .
RUN pip install -r requirements.txt

FROM base AS runtime
RUN useradd --create-home --uid 10001 appuser
COPY --from=builder /opt/venv /opt/venv
COPY src ./src
COPY deploy/gunicorn.conf.py ./deploy/
# Kod appuser tarafından okunabilsin
RUN chmod -R a+rX /app/src /app/deploy \
    && mkdir -p /app/data && chown appuser:appuser /app/data

# CI commit kimliğini build-arg olarak veriyor
ARG GIT_SHA=unknown
ENV GIT_SHA=${GIT_SHA} \
    APP_ENV=production \
    PYTHONPATH=/app/src \
    PORT=8000 \
    DATABASE_PATH=/app/data/events.db

USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:%s/health' % os.environ['PORT'], timeout=4)"

CMD ["gunicorn", "--config", "deploy/gunicorn.conf.py", "etkinlik:create_app()"]
