"""İzleme testleri: /health, /metrics ve JSON loglar."""

import json
import logging

from etkinlik.logging_config import JsonFormatter


def test_health_ok_surum_commit_ve_veritabani(client):
    response = client.get("/health")
    body = response.get_json()
    assert response.status_code == 200
    assert body["status"] == "ok"
    assert body["checks"]["database"] == "ok"
    assert {"version", "commit", "environment"} <= set(body)
    assert response.text.startswith('{\n  "status": "ok"')  # tarayıcıda okunabilsin


def test_health_tablo_yoksa_503(client, conn):
    """Dosya açılsa bile tablolar yoksa sayfalar çalışmaz, /health bunu görmeli."""
    conn.execute("DROP TABLE registrations")
    conn.execute("DROP TABLE events")
    response = client.get("/health")
    assert response.status_code == 503
    assert response.get_json()["checks"]["database"] == "error"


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
    with caplog.at_level(logging.INFO), client:  # with client: istek bilgisi blok bitene kadar durur
        response = client.get("/api/events")
        record = next(r for r in caplog.records if r.getMessage() == "http_request")
        line = JsonFormatter().format(record)
    payload = json.loads(line)
    assert "\n" not in line
    assert payload["request_id"] == response.headers["X-Request-ID"]
    assert (payload["level"], payload["path"], payload["status"]) == ("INFO", "/api/events", 200)
