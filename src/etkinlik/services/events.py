"""F1 etkinlik oluşturma, F2 listeleme, arama ve detay."""

import logging
from datetime import datetime

from ..db import Connection, transaction
from ..errors import NotFoundError, ValidationError
from .validation import clean_text, fold, local_now, parse_capacity, parse_event_date

logger = logging.getLogger(__name__)

# Doluluk için kayıtlı kişi sayısıyla birlikte okunuyor
EVENT_SELECT = """
    SELECT e.id, e.title, e.description, e.location, e.event_date, e.capacity, e.created_at,
           COUNT(r.id) AS registered_count
    FROM events e LEFT JOIN registrations r ON r.event_id = e.id
"""


def _with_occupancy(row) -> dict:
    remaining = row["capacity"] - row["registered_count"]
    return {
        **row,
        "remaining_seats": max(remaining, 0),
        "is_full": remaining <= 0,
        "is_past": datetime.fromisoformat(row["event_date"]) < local_now(),
    }


def validate_event(data: dict) -> dict:
    """Hatalı alanların hepsini tek ValidationError ile döndürür."""
    errors: dict[str, str] = {}
    cleaned = {
        "title": clean_text(data, "title", errors, label="Etkinlik adı", min_len=3, max_len=120),
        "description": clean_text(
            data, "description", errors, label="Açıklama", max_len=1000, required=False
        ),
        "location": clean_text(data, "location", errors, label="Konum", min_len=2, max_len=120),
        "event_date": parse_event_date(data, errors),
        "capacity": parse_capacity(data, errors),
    }
    if errors:
        raise ValidationError("Etkinlik bilgileri geçersiz.", errors)
    return cleaned


def create_event(conn: Connection, data: dict) -> dict:
    """F1: Yeni etkinlik oluşturur."""
    event = validate_event(data)
    values = (event["title"], event["description"], event["location"], event["event_date"], event["capacity"])
    with transaction(conn):
        # Düğmeye çift tıklanınca form iki kez gönderiliyor, aynı etkinlik bir kez eklensin
        existing = conn.execute(
            "SELECT id FROM events "
            "WHERE (title, description, location, event_date, capacity) = (?, ?, ?, ?, ?)",
            values,
        ).fetchone()
        if existing:
            return get_event(conn, existing["id"])
        row = conn.execute(
            "INSERT INTO events (title, description, location, event_date, capacity) "
            "VALUES (?, ?, ?, ?, ?) RETURNING id",
            values,
        ).fetchone()
    logger.info("event_created", extra={"event_id": row["id"], "capacity": event["capacity"]})
    return get_event(conn, row["id"])


def list_events(conn: Connection, query: str = "") -> list[dict]:
    """F2: Tarihe göre liste, `query` varsa ad veya konumda arar."""
    query = fold(query)
    rows = conn.execute(EVENT_SELECT + " GROUP BY e.id ORDER BY e.event_date, e.id").fetchall()
    # SQLite'ın LIKE ve lower() işlevleri Ş, İ, Ö gibi harfleri çevirmediği için arama Python'da
    return [
        _with_occupancy(row) for row in rows if query in fold(row["title"]) or query in fold(row["location"])
    ]


def get_event(conn: Connection, event_id: int) -> dict:
    """F2: Etkinlik detayı."""
    row = None
    if event_id < 2**53 - 1:  # daha büyük sayılar veritabanında hata veriyor
        row = conn.execute(EVENT_SELECT + " WHERE e.id = ? GROUP BY e.id", (event_id,)).fetchone()
    if row is None:
        raise NotFoundError("Etkinlik bulunamadı.")
    return _with_occupancy(row)


def get_stats(conn: Connection) -> dict:
    """/metrics için sayılar."""
    events = list_events(conn)
    return {
        "events_total": len(events),
        "registrations_total": sum(e["registered_count"] for e in events),
        "full_events": sum(e["is_full"] for e in events),
    }
