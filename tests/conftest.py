import pytest

from etkinlik import create_app
from etkinlik.db import get_db


@pytest.fixture()
def app(tmp_path):
    """Her test için boş veritabanlı uygulama (CSRF kapalı)."""
    return create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(tmp_path / "test.db"),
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
def past_event(conn):
    """Geçmiş etkinliğin id'si. Servis geçmiş tarihi kabul etmediği için doğrudan ekleniyor."""
    sql = "INSERT INTO events (title, location, event_date, capacity) VALUES (?, ?, ?, ?)"
    return conn.execute(sql, ("Geçen Yılın Etkinliği", "Salon", "2020-01-01T10:00", 5)).lastrowid


@pytest.fixture()
def register(client):
    """API ile kayıt isteği gönderir."""

    def _register(event_id, email="ali@ornek.com", full_name="Ali Veli"):
        return client.post(
            f"/api/events/{event_id}/registrations", json={"full_name": full_name, "email": email}
        )

    return _register
