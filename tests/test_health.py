"""İzleme testleri: /health, /metrics ve JSON loglar."""

import json
import logging

from flask import g

from etkinlik.logging_config import JsonFormatter
from etkinlik.routes import health as health_module


def test_health_ok_surum_commit_ve_veritabani(client):
    response = client.get("/health")
    body = response.get_json()
    assert response.status_code == 200
    assert body["status"] == "ok"
    assert body["checks"]["database"] == "ok"
    assert {"version", "commit", "environment"} <= set(body)


def test_health_veritabani_yoksa_503(client, monkeypatch):
    def broken_db():
        raise RuntimeError("veritabanına erişilemiyor")

    monkeypatch.setattr(health_module, "get_db", broken_db)
    response = client.get("/health")
    assert response.status_code == 503
    assert response.get_json()["checks"]["database"] == "error"


def test_health_tablo_yoksa_503(client, conn):
    """Dosya açılsa bile tablolar yoksa sayfalar çalışmaz, /health bunu görmeli."""
    conn.execute("DROP TABLE registrations")
    conn.execute("DROP TABLE events")
    assert client.get("/health").status_code == 503


def test_metrics_etkinlik_ve_kayit_sayilari(client, make_event, register):
    event = make_event(capacity=1)
    register(event["id"])
    assert client.get("/metrics").get_json() == {
        "events_total": 1,
        "registrations_total": 1,
        "full_events": 1,
    }


def test_istek_logu_json_ve_request_id_iceriyor(client, caplog):
    """Her istek tek satır JSON loglanır, request_id başlıktakiyle aynı."""
    with caplog.at_level(logging.INFO):
        response = client.get("/api/events")
    record = next(r for r in caplog.records if r.getMessage() == "http_request")
    line = JsonFormatter().format(record)
    payload = json.loads(line)
    assert "\n" not in line
    assert payload["request_id"] == response.headers["X-Request-ID"]
    assert (payload["level"], payload["path"], payload["status"]) == ("INFO", "/api/events", 200)


def test_istek_sirasindaki_her_log_satirinda_request_id_var(app):
    """Hata ve traceback satırları da X-Request-ID ile bulunabilir."""
    with app.test_request_context("/api/events"):
        g.request_id = "abc123"
        record = logging.makeLogRecord({"msg": "unhandled_exception", "levelname": "ERROR"})
        assert json.loads(JsonFormatter().format(record))["request_id"] == "abc123"
