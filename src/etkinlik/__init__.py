"""Flask uygulama fabrikası."""

import logging

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

from . import db
from .config import DEFAULT_SECRET_KEY, Config
from .errors import ServiceError
from .logging_config import init_logging
from .security import init_security

logger = logging.getLogger(__name__)

# Werkzeug'un İngilizce hata mesajları yerine
HTTP_MESSAGES_TR = {
    400: "İstek geçersiz.",
    404: "Aradığınız sayfa bulunamadı.",
    405: "Bu adres bu HTTP metodunu desteklemiyor.",
    413: "Gönderilen veri çok büyük.",
}


def _error_response(status: int, body: dict):
    # API ve izleme adreslerinde JSON, web sayfalarında HTML
    if request.path.startswith(("/api/", "/health", "/metrics")):
        return jsonify(body), status
    return render_template("error.html", code=status, message=body["message"]), status


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(ServiceError)
    def handle_service_error(exc: ServiceError):
        logger.warning(
            "request_rejected", extra={"error": exc.code, "reason": exc.message, "path": request.path}
        )
        return _error_response(exc.status_code, exc.to_dict())

    @app.errorhandler(HTTPException)
    def handle_http_error(exc: HTTPException):
        code = exc.code or 500
        message = HTTP_MESSAGES_TR.get(code, exc.description or "")
        return _error_response(code, {"error": exc.name.lower().replace(" ", "_"), "message": message})

    @app.errorhandler(Exception)
    def handle_unexpected(exc: Exception):
        logger.exception("unhandled_exception", extra={"path": request.path})
        return _error_response(500, {"error": "internal_error", "message": "Beklenmeyen bir hata oluştu."})


def create_app(config_overrides: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(config_overrides or {})
    app.json.ensure_ascii = False  # Türkçe karakterler bozulmasın
    app.json.compact = True  # smoke test tek satır JSON arıyor

    if app.config["APP_ENV"] == "production":
        # Varsayılan anahtar depoda açık, canlıda onunla açılmasın
        if app.config["SECRET_KEY"] == DEFAULT_SECRET_KEY:
            raise RuntimeError("Canlı ortamda SECRET_KEY tanımlanmalı (varsayılan anahtarla açılmaz).")
        # Render proxy arkasında, gerçek istemci IP'si X-Forwarded-For'da
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

    init_logging(app)  # CSRF'ten önce, reddedilen istekler de loglansın
    init_security(app)
    register_error_handlers(app)
    db.init_app(app)

    from .routes import api_bp, health_bp, web_bp

    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(health_bp)

    logger.info(
        "app_started",
        extra={
            "version": app.config["APP_VERSION"],
            "commit": app.config["GIT_SHA"],
            "environment": app.config["APP_ENV"],
            "database": db.engine_name(app.config["DATABASE_URL"]),
        },
    )
    return app
