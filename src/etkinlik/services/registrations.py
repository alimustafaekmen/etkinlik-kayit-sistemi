"""F3 katılımcı kaydı, F4 kontenjan kontrolü."""

import logging
from datetime import datetime

from ..db import Connection, transaction
from ..errors import CapacityFullError, DuplicateRegistrationError, ValidationError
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
