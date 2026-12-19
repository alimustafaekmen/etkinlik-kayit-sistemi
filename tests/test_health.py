"""İzleme testleri: /health, /metrics ve JSON loglar."""

import json
import logging

from flask import g

from etkinlik.logging_config import JsonFormatter
from etkinlik.routes import health as health_module


def test_health_ok_surum_commit_ve_veritabani(client):
    """/health durum, veritabanı, sürüm ve commit bilgisini döner."""
    response = client.get("/health")
    body = response.get_json()
    assert response.status_code == 200
    assert body["status"] == "ok"
    assert body["checks"]["database"] == "ok"
    assert {"version", "commit", "environment", "uptime_seconds"} <= set(body)


def test_health_veritabani_yoksa_503(client, monkeypatch):
    """Veritabanına ulaşılamazsa 503."""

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


def test_metrics_istek_ve_is_sayaclari(client, make_event, register):
    """/metrics istek sayaçlarını ve iş metriklerini döner."""
    event = make_event(capacity=1)
    register(event["id"])
    client.get("/api/events/9999")  # 404

    body = client.get("/metrics").get_json()
    assert body["http"]["requests_total"] >= 3
    assert body["http"]["responses_by_status"]["4xx"] >= 1
    assert body["business"] == {"events_total": 1, "registrations_total": 1, "full_events": 1}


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
