"""Girdi doğrulama. Hatalar `errors` sözlüğüne alan adıyla yazılır."""

import re
import unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo

TIMEZONE = ZoneInfo("Europe/Istanbul")
DATE_FORMAT = "%Y-%m-%dT%H:%M"  # HTML datetime-local biçimi
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)*\.[a-z]{2,}")


def local_now() -> datetime:
    """İstanbul saatiyle şu an (saniyesiz)."""
    return datetime.now(TIMEZONE).replace(tzinfo=None, second=0, microsecond=0)


def fold(text: str) -> str:
    """Karşılaştırma için sadeleştirir: 'İREM  Işık' -> 'irem isik'."""
    text = unicodedata.normalize("NFKD", text.casefold().replace("ı", "i"))
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).split())


def clean_text(data: dict, field: str, errors: dict, *, label: str, max_len, min_len=0, required=True) -> str:
    value = data.get(field) or ""
    if not isinstance(value, str):  # JSON'dan sayı veya liste gelebilir
        errors[field] = f"{label} metin olmalı."
        return ""
    value = value.replace("\r\n", "\n").strip()  # tarayıcı satır sonunu CRLF gönderir
    if re.search("[\x00\ud800-\udfff]", value):  # NUL ve yarım emoji veritabanına yazılamıyor
        errors[field] = f"{label} geçersiz karakter içeriyor."
        return ""
    if required and not value:
        errors[field] = f"{label} zorunlu."
    elif value and len(value) < min_len:
        errors[field] = f"{label} en az {min_len} karakter olmalı."
    elif len(value) > max_len:
        errors[field] = f"{label} en fazla {max_len} karakter olabilir."
    return value


def parse_event_date(data: dict, errors: dict) -> str:
    value = str(data.get("event_date") or "").strip()
    try:
        date = datetime.fromisoformat(value)
        if date.tzinfo:  # "...T14:30Z" gibi tarihler İstanbul saatine çevrilir
            date = date.astimezone(TIMEZONE).replace(tzinfo=None)
    except (ValueError, OverflowError):  # 9999-12-31T23:59-10:00 gibi uç tarihler OverflowError verir
        errors["event_date"] = "Geçerli bir tarih ve saat girin." if value else "Tarih ve saat zorunlu."
        return ""
    if date <= local_now():
        errors["event_date"] = "Etkinlik tarihi gelecekte olmalı."
    return date.strftime(DATE_FORMAT)


def parse_capacity(data: dict, errors: dict) -> int:
    value = data.get("capacity")
    if value in (None, ""):
        errors["capacity"] = "Kontenjan zorunlu."
        return 0
    try:
        capacity = int(str(value))
    except ValueError:
        errors["capacity"] = "Kontenjan tam sayı olmalı."
        return 0
    if not 1 <= capacity <= 10_000:
        errors["capacity"] = "Kontenjan 1 ile 10.000 arasında olmalı."
    return capacity


def clean_email(data: dict, errors: dict) -> str:
    """Küçük harfe çevirir (Ali@X.com = ali@x.com) ve biçimi kontrol eder."""
    email = str(data.get("email") or "").strip().lower()
    if not email:
        errors["email"] = "E-posta zorunlu."
    elif len(email) > 254 or not EMAIL_RE.fullmatch(email):
        errors["email"] = "Geçerli bir e-posta adresi girin."
    return email
