"""JSON loglar ve istek kimliği (X-Request-ID)."""

import json
import logging
import sys
import time
import uuid
from datetime import UTC, datetime

from flask import Flask, g, has_request_context, request

from .errors import ServiceError

# LogRecord'un kendi alanları, geri kalanlar extra={...} ile geliyor
_RECORD_KEYS = set(vars(logging.makeLogRecord({}))) | {"message", "asctime"}
_QUIET_PATHS = ("/health", "/static/")  # sık health check'ler logu doldurmasın

logger = logging.getLogger("etkinlik.http")


def log_rejected(exc: ServiceError) -> None:
    """Kurala takılan istek (kontenjan dolu, geçersiz bilgi...) loglarda nedeniyle aranabilsin."""
    logger.warning("request_rejected", extra={"error": exc.code, "reason": exc.message, "path": request.path})


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        payload.update({k: v for k, v in vars(record).items() if k not in _RECORD_KEYS})
        # İstek sırasında yazılan her log satırı (hata ve traceback dahil) X-Request-ID ile bulunabilsin
        if has_request_context() and "request_id" in g:
            payload.setdefault("request_id", g.request_id)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, default=str)


def init_logging(app: Flask) -> None:
    root = logging.getLogger()
    # Testlerde create_app tekrar çağrılınca handler çoğalmasın
    if not any(isinstance(h.formatter, JsonFormatter) for h in root.handlers):
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        root.addHandler(handler)
    root.setLevel(app.config["LOG_LEVEL"])
    logging.getLogger("werkzeug").setLevel(logging.WARNING)  # istek logunu kendimiz yazıyoruz

    @app.before_request
    def _start_request() -> None:
        g.started = time.perf_counter()
        g.request_id = uuid.uuid4().hex[:12]

    @app.after_request
    def _log_request(response):
        duration_ms = round((time.perf_counter() - g.started) * 1000, 2)
        response.headers["X-Request-ID"] = g.request_id
        quiet = request.path.startswith(_QUIET_PATHS)
        if response.status_code >= 500:
            level = logging.ERROR
        elif response.status_code >= 400:
            level = logging.WARNING
        else:
            level = logging.DEBUG if quiet else logging.INFO
        logger.log(
            level,
            "http_request",
            extra={
                "method": request.method,
                "path": request.path,
                "status": response.status_code,
                "duration_ms": duration_ms,
                "request_id": g.request_id,
            },
        )
        return response
