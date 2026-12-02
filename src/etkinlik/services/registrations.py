"""F3 katılımcı kaydı, F4 kontenjan kontrolü, F5 kayıt iptali."""

import logging
from datetime import datetime

from ..db import Connection, is_postgres, transaction
from ..errors import CapacityFullError, DuplicateRegistrationError, NotFoundError, ValidationError
from .events import get_event
from .validation import clean_email, clean_text, local_now, mask_email

logger = logging.getLogger(__name__)


def register_participant(conn: Connection, event_id: int, data: dict, now: datetime | None = None) -> dict:
    """F3 + F4: Katılımcı kaydı. Sayım ve INSERT aynı transaction'da, kilit altında yapılıyor."""
    errors: dict[str, str] = {}
    full_name = clean_text(data, "full_name", errors, label="Ad soyad", min_len=3, max_len=100)
    email = clean_email(data.get("email"), errors)
    if errors:
        raise ValidationError("Kayıt bilgileri geçersiz.", errors)

    with transaction(conn):
        if is_postgres(conn):
            conn.execute("SELECT id FROM events WHERE id = ? FOR UPDATE", (event_id,))
        event = get_event(conn, event_id, now or local_now())
        if event["is_past"]:
            raise ValidationError("Tarihi geçmiş bir etkinliğe kayıt yapılamaz.")
        if conn.execute(
            "SELECT 1 FROM registrations WHERE event_id = ? AND email = ?", (event_id, email)
        ).fetchone():
            raise DuplicateRegistrationError("Bu e-posta adresiyle bu etkinliğe zaten kayıt var.")
        if event["is_full"]:
            raise CapacityFullError(
                f"Kontenjan dolu ({event['registered_count']}/{event['capacity']}). Kayıt yapılamadı."
            )
        row = conn.execute(
            "INSERT INTO registrations (event_id, full_name, email) VALUES (?, ?, ?) RETURNING id",
            (event_id, full_name, email),
        ).fetchone()

    logger.info(
        "participant_registered",
        extra={
            "event_id": event_id,
            "registered_count": event["registered_count"] + 1,
            "capacity": event["capacity"],
        },
    )
    return {
        "id": row["id"],
        "event_id": event_id,
        "full_name": full_name,
        "email": mask_email(email),
        "remaining_seats": event["remaining_seats"] - 1,
    }


def cancel_registration(conn: Connection, event_id: int, email, full_name) -> None:
    """F5: E-posta ve ad soyad tutarsa kaydı siler; boşalan yere başka biri kaydolabilir."""
    errors: dict[str, str] = {}
    email = clean_email(email, errors)
    full_name = clean_text({"full_name": full_name}, "full_name", errors, label="Ad soyad", max_len=100)
    if errors:
        raise ValidationError("Kayıt bilgileri geçersiz.", errors)
    if get_event(conn, event_id)["is_past"]:
        raise ValidationError("Tarihi geçmiş bir etkinlikte kayıt iptal edilemez.")
    row = conn.execute(
        "SELECT id, full_name FROM registrations WHERE event_id = ? AND email = ?", (event_id, email)
    ).fetchone()
    # Ad Python'da karşılaştırılıyor (SQLite lower() Türkçe harfleri çevirmiyor).
    # Hangi bilgi yanlış olursa olsun aynı mesaj, e-postanın kayıtlı olup olmadığı belli olmasın.
    if row is None or row["full_name"].casefold() != full_name.casefold():
        raise NotFoundError("Bu bilgilerle bu etkinliğe ait bir kayıt bulunamadı.")
    conn.execute("DELETE FROM registrations WHERE id = ?", (row["id"],))
    logger.info("registration_cancelled", extra={"event_id": event_id})


def mask_name(full_name: str) -> str:
    """Zeynep Kurt -> Zeynep K. (herkese açık listede tam ad görünmesin, iptal için ad soyad gerekiyor)"""
    parts = full_name.split()
    return f"{parts[0]} {parts[-1][0]}." if len(parts) > 1 else full_name


def list_registrations(conn: Connection, event_id: int) -> list[dict]:
    """Kayıt sırasına göre katılımcılar (ad ve e-posta maskeli)."""
    rows = conn.execute(
        "SELECT id, full_name, email, registered_at FROM registrations WHERE event_id = ? ORDER BY id",
        (event_id,),
    ).fetchall()
    return [
        {**row, "full_name": mask_name(row["full_name"]), "email": mask_email(row["email"])} for row in rows
    ]
