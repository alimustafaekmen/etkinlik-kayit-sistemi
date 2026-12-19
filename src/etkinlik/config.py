"""Uygulama ayarları. Değerler ortam değişkenlerinden okunur."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]  # proje kökü
DEFAULT_SECRET_KEY = "dev-secret-degistirin"  # sadece geliştirme için, canlıda kabul edilmez


class Config:
    APP_NAME = "Etkinlik Kayıt Sistemi"
    APP_VERSION = "1.0.0"
    APP_ENV = os.environ.get("APP_ENV", "development")
    GIT_SHA = os.environ.get("GIT_SHA") or "unknown"  # Docker imajı derlenirken verilir
    REPO_URL = "https://github.com/alimustafaekmen/etkinlik-kayit-sistemi"

    SECRET_KEY = os.environ.get("SECRET_KEY", DEFAULT_SECRET_KEY)
    DATABASE_PATH = os.environ.get("DATABASE_PATH", str(BASE_DIR / "data" / "events.db"))
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
    SEED_DEMO_DATA = os.environ.get("SEED_DEMO_DATA", "").lower() == "true"

    CSRF_ENABLED = True  # testlerde kapatılıyor
    SESSION_COOKIE_SAMESITE = "Lax"
    MAX_CONTENT_LENGTH = 64 * 1024  # 64 KB'tan büyük istek 413 alır
