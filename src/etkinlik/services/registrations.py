"""F3 katılımcı kaydı, F4 kontenjan kontrolü, F5 kayıt iptali."""

import logging

from ..db import Connection, transaction
from ..errors import CapacityFullError, DuplicateRegistrationError, NotFoundError, ValidationError
from .events import get_event
from .validation import clean_email, clean_text, fold

logger = logging.getLogger(__name__)


def register_participant(conn: Connection, event_id: int, data: dict) -> dict:
    """F3 + F4: Katılımcı kaydı. Sayım ve INSERT aynı transaction'da, kilit altında yapılıyor."""
    errors: dict[str, str] = {}
    full_name = clean_text(data, "full_name", errors, label="Ad soyad", min_len=3, max_len=100)
    email = clean_email(data, errors)
    if errors:
        raise ValidationError("Ad soyad veya e-posta hatalı. İşaretli alanları düzeltin.", errors)

    with transaction(conn):
        event = get_event(conn, event_id)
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
        "remaining_seats": event["remaining_seats"] - 1,
    }


def cancel_registration(conn: Connection, event_id: int, data: dict) -> None:
    """F5: E-posta ve ad soyad tutarsa kaydı siler; boşalan yere başka biri kaydolabilir."""
    errors: dict[str, str] = {}
    full_name = clean_text(data, "full_name", errors, label="Ad soyad", max_len=100)
    email = clean_email(data, errors)
    if errors:
        raise ValidationError("Ad soyad veya e-posta hatalı. İşaretli alanları düzeltin.", errors)
    if get_event(conn, event_id)["is_past"]:
        raise ValidationError("Tarihi geçmiş bir etkinlikte kayıt iptal edilemez.")
    row = conn.execute(
        "SELECT id, full_name FROM registrations WHERE event_id = ? AND email = ?", (event_id, email)
    ).fetchone()
    # Hangi bilgi yanlış olursa olsun aynı mesaj, buradan bir e-postanın kayıtlı olduğu anlaşılmasın
    if row is None or fold(row["full_name"]) != fold(full_name):
        raise NotFoundError("Bu bilgilerle bu etkinliğe ait bir kayıt bulunamadı.")
    conn.execute("DELETE FROM registrations WHERE id = ?", (row["id"],))
    logger.info("registration_cancelled", extra={"event_id": event_id})


def mask_name(full_name: str) -> str:
    """Zeynep Kurt -> Zeynep K. (herkese açık listede tam ad görünmesin, iptal için ad soyad gerekiyor)"""
    parts = full_name.split()
    return f"{parts[0]} {parts[-1][0]}." if len(parts) > 1 else full_name


def list_registrations(conn: Connection, event_id: int) -> list[dict]:
    """Kayıt sırasına göre katılımcılar (soyad kısaltılmış)."""
    rows = conn.execute(
        "SELECT id, full_name, registered_at FROM registrations WHERE event_id = ? ORDER BY id",
        (event_id,),
    ).fetchall()
    return [{**row, "full_name": mask_name(row["full_name"])} for row in rows]
