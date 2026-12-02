"""Formlar için CSRF koruması ve güvenlik başlıkları."""

import secrets

from flask import Flask, request, session

from .errors import ValidationError

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
    # Sadece kendi CSS ve görsellerimiz, inline stil ve script yok
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data:; style-src 'self'; "
        "form-action 'self'; frame-ancestors 'none'; base-uri 'self'"
    ),
}


def csrf_token() -> str:
    """Formlara gizli alan olarak eklenen, oturuma bağlı token."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def init_security(app: Flask) -> None:
    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def _check_csrf() -> None:
        # Sadece web formları. JSON API application/json istediği için başka sitedeki form tetikleyemez.
        if not app.config["CSRF_ENABLED"] or request.method != "POST" or request.blueprint != "web":
            return
        expected = session.get("csrf_token", "")
        sent = request.form.get("csrf_token", "")
        # compare_digest ASCII olmayan str'de hata veriyor, bytes karşılaştırıyorum
        if not expected or not secrets.compare_digest(expected.encode(), sent.encode()):
            raise ValidationError("Geçersiz veya süresi dolmuş form. Sayfayı yenileyip tekrar deneyin.")

    @app.after_request
    def _add_security_headers(response):
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        return response
