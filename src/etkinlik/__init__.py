"""Flask uygulama fabrikası."""

import logging

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from .config import DEFAULT_SECRET_KEY, Config
from .db import close_db, get_db, init_schema
from .errors import ServiceError
from .logging_config import init_logging, log_rejected
from .routes.api import api_bp
from .routes.health import health_bp
from .routes.web import web_bp
from .security import init_security
from .seed import seed_demo_data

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
        log_rejected(exc)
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
    app.json.compact = False  # /health ve /metrics tarayıcıda satır satır görünsün
    app.json.sort_keys = False

    if app.config["APP_ENV"] == "production":
        # Varsayılan anahtar depoda açık, canlıda onunla açılmasın
        if app.config["SECRET_KEY"] in (None, "", DEFAULT_SECRET_KEY):
            raise RuntimeError("Canlı ortamda SECRET_KEY tanımlanmalı (varsayılan anahtarla açılmaz).")
        app.config["SESSION_COOKIE_SECURE"] = True  # çerez sadece HTTPS ile gider

    init_logging(app)  # CSRF'ten önce, reddedilen istekler de loglansın
    init_security(app)
    register_error_handlers(app)
    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(health_bp)

    app.teardown_appcontext(close_db)
    with app.app_context():
        init_schema(get_db())
        if app.config["SEED_DEMO_DATA"]:
            seed_demo_data(get_db())

    logger.info(
        "app_started",
        extra={
            "version": app.config["APP_VERSION"],
            "commit": app.config["GIT_SHA"],
            "environment": app.config["APP_ENV"],
        },
    )
    return app
