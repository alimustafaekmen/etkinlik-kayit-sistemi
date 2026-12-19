"""Veritabanı katmanı ve demo verisi testleri."""

import sqlite3

import pytest

from etkinlik import create_app, services
from etkinlik.db import transaction
from etkinlik.seed import DEMO_EVENTS, seed_demo_data

EVENT_SQL = "INSERT INTO events (title, location, event_date, capacity) VALUES (?, ?, ?, ?)"
PERSON_SQL = "INSERT INTO registrations (event_id, full_name, email) VALUES (?, ?, ?)"


@pytest.mark.parametrize(
    ("sql", "values"),
    [
        (EVENT_SQL, ("ab", "Salon", "2030-01-01T10:00", 10)),  # kısa ad
        (EVENT_SQL, ("Etkinlik", "Salon", "01.01.2030 10:00", 10)),  # tarih biçimi
        (EVENT_SQL, ("Etkinlik", "Salon", "2030-02-30T10:00", 10)),  # olmayan gün
        (EVENT_SQL, ("Etkinlik", "Salon", "2030-01-01T10:00", 0)),
        (EVENT_SQL, ("Etkinlik", "Salon", "2030-01-01T10:00", "on")),  # sayı olmayan kontenjan
        (PERSON_SQL, (1, "Ali Veli", "ALI@ornek.com")),  # e-posta küçük harfle saklanır
        (PERSON_SQL, (1, "Ali Veli", "ali@ornek.com")),  # aynı e-posta ikinci kez
        (PERSON_SQL, (99, "Ali Veli", "veli@ornek.com")),  # olmayan etkinlik
    ],
)
def test_gecersiz_satir_veritabanina_yazilamaz(conn, sql, values):
    """Kurallar uygulama atlansa da schema.sql'deki kısıtlarla korunuyor."""
    conn.execute(EVENT_SQL, ("Etkinlik", "Salon", "2030-01-01T10:00", 10))
    conn.execute(PERSON_SQL, (1, "Ali Veli", "ali@ornek.com"))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(sql, values)


def test_hata_olursa_transaction_geri_alinir(conn):
    """Hata olursa INSERT geri alınır."""
    with pytest.raises(RuntimeError), transaction(conn):
        conn.execute(EVENT_SQL, ("Etkinlik", "Salon", "2030-01-01T10:00", 1))
        raise RuntimeError("iptal")
    assert services.list_events(conn) == []


def test_veri_yeniden_baslatmada_kalir(tmp_path):
    """Veri SQLite dosyasında, klasör yoksa oluşturulur, uygulama yeniden açılınca kayıt duruyor."""
    config = {"TESTING": True, "DATABASE_PATH": str(tmp_path / "yeni" / "events.db"), "SEED_DEMO_DATA": False}
    event = {"title": "Kalıcılık", "location": "Lab", "event_date": "2030-01-01T10:00", "capacity": 5}
    assert create_app(config).test_client().post("/api/events", json=event).status_code == 201
    assert create_app(config).test_client().get("/api/events").get_json()["events"][0]["title"] == "Kalıcılık"


def test_demo_verisi_bir_kez_eklenir(conn):
    """6 demo etkinlik (1 geçmiş, 1 dolu, 1 neredeyse dolu), ikinci kez eklenmez."""
    seed_demo_data(conn)
    seed_demo_data(conn)
    events = services.list_events(conn)
    assert len(events) == len(DEMO_EVENTS) == 6
    assert sum(e["is_past"] for e in events) == 1
    assert sum(e["is_full"] for e in events) == 1
    assert any(e["remaining_seats"] == 2 for e in events)
    assert services.get_stats(conn)["registrations_total"] == sum(e[2] for e in DEMO_EVENTS)
