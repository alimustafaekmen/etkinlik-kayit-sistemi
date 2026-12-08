import os
from urllib.parse import urlsplit

import pytest

from etkinlik import create_app
from etkinlik.db import connect, get_db, init_schema

# Tanımlıysa testler PostgreSQL'de çalışır (CI'daki ikinci adım), örnek:
# TEST_DATABASE_URL=postgresql://postgres:test@localhost:5432/etkinlik pytest
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "")


def pytest_sessionstart(session):
    # Testler tabloları TRUNCATE ediyor, canlı veritabanı yanlışlıkla silinmesin
    if TEST_DATABASE_URL and urlsplit(TEST_DATABASE_URL).hostname not in ("localhost", "127.0.0.1"):
        pytest.exit("TEST_DATABASE_URL sadece yerel bir PostgreSQL olabilir (localhost).", returncode=2)


@pytest.fixture()
def app(tmp_path):
    """Her test için boş veritabanlı uygulama (CSRF kapalı)."""
    if TEST_DATABASE_URL:
        conn = connect(TEST_DATABASE_URL)
        init_schema(conn)
        conn.execute("TRUNCATE registrations, events RESTART IDENTITY CASCADE")
        conn.close()
    return create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(tmp_path / "test.db"),
            "DATABASE_URL": TEST_DATABASE_URL,
            "SECRET_KEY": "test",
            "CSRF_ENABLED": False,
            "SEED_DEMO_DATA": False,
        }
    )


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def conn(app):
    with app.app_context():
        yield get_db()


@pytest.fixture()
def make_event(client):
    """API ile etkinlik oluşturur (varsayılan 2 kişilik)."""

    def _make(**overrides):
        payload = {
            "title": "DevOps Buluşması",
            "location": "Beykoz Kampüsü",
            "event_date": "2030-05-20T19:00",
            "capacity": 2,
        }
        response = client.post("/api/events", json={**payload, **overrides})
        assert response.status_code == 201, response.get_json()
        return response.get_json()["event"]

    return _make


@pytest.fixture()
def register(client):
    """API ile kayıt isteği gönderir."""

    def _register(event_id, email="ali@ornek.com", full_name="Ali Veli"):
        return client.post(
            f"/api/events/{event_id}/registrations", json={"full_name": full_name, "email": email}
        )

    return _register
