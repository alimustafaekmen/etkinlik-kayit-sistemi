"""Veritabanı katmanı ve demo verisi testleri."""

import os
import subprocess
import sys
from pathlib import Path

import psycopg
import pytest

from etkinlik import services
from etkinlik.db import connect, transaction
from etkinlik.seed import DEMO_EVENTS, seed_demo_data


def test_soru_isareti_parametresi_ve_sutun_adiyla_okuma(conn):
    """İki motorda da "?" parametresi ve sütun adıyla okuma çalışır."""
    row = conn.execute("SELECT ? AS title, ? AS capacity", ("Docker", 30)).fetchone()
    assert row == {"title": "Docker", "capacity": 30}


def test_hata_olursa_transaction_geri_alinir(conn):
    """Hata olursa INSERT geri alınır."""
    with pytest.raises(RuntimeError), transaction(conn):
        conn.execute("INSERT INTO events (title, location, event_date, capacity) VALUES ('A', 'B', 'C', 1)")
        raise RuntimeError("iptal")
    assert services.list_events(conn) == []


def test_hatali_adres_sifreyi_hata_mesajinda_gostermez(tmp_path, monkeypatch):
    """Hatalı DATABASE_URL SQLite dosyası sanılmaz, mesajda şifre görünmez."""
    monkeypatch.chdir(tmp_path)
    with pytest.raises(psycopg.Error) as exc_info:
        connect("postgresql+psycopg://kullanici:gizli@localhost/db")
    assert "gizli" not in str(exc_info.value)
    assert list(tmp_path.iterdir()) == []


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


def test_test_veritabani_sadece_localhost_olabilir():
    """Testler TRUNCATE yaptığı için uzak (canlı) bir veritabanı adresiyle pytest hiç başlamaz."""
    env = {**os.environ, "TEST_DATABASE_URL": "postgresql://u:gizli@ep-ornek.neon.tech/neondb"}
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--co", "tests/test_db.py"],
        env=env,
        cwd=Path(__file__).parents[1],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "sadece yerel bir PostgreSQL" in result.stdout + result.stderr
    assert "gizli" not in result.stdout + result.stderr
