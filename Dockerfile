FROM python:3.15-slim
WORKDIR /app

# Paketler önce kuruluyor, kod değişince bu katman önbellekten gelir
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src

# Uygulama root olmayan kullanıcıyla çalışır, sadece data klasörüne yazabilir
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin appuser \
    && mkdir data && chown appuser data
USER appuser

# CI commit kimliğini build-arg olarak veriyor, /health'te görünüyor
ARG GIT_SHA=unknown
ENV GIT_SHA=${GIT_SHA} \
    APP_ENV=production \
    DATABASE_PATH=/app/data/events.db \
    PYTHONPATH=/app/src \
    PYTHONUNBUFFERED=1

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--threads", "4", "--no-control-socket", "etkinlik:create_app()"]
