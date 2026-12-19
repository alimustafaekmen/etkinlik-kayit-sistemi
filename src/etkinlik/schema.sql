-- Veri modeli (SQLite): bir etkinliğin birden çok kaydı olur (events 1 - N registrations).
-- Uygulama girdileri zaten kontrol ediyor; CHECK'ler veritabanına doğrudan yazılan hatalı satırı da engeller.

CREATE TABLE IF NOT EXISTS events (
    id          INTEGER PRIMARY KEY,
    title       TEXT    NOT NULL CHECK (length(title) BETWEEN 3 AND 120),
    description TEXT    NOT NULL DEFAULT '' CHECK (length(description) <= 1000),
    location    TEXT    NOT NULL CHECK (length(location) BETWEEN 2 AND 120),
    -- Etkinliğin başlangıcı, İstanbul saati: 2026-12-27T14:00
    event_date  TEXT    NOT NULL CHECK (event_date IS strftime('%Y-%m-%dT%H:%M', event_date)),
    capacity    INTEGER NOT NULL CHECK (capacity BETWEEN 1 AND 10000),
    -- Sistem zamanı, UTC
    created_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
) STRICT;

CREATE TABLE IF NOT EXISTS registrations (
    id            INTEGER PRIMARY KEY,
    event_id      INTEGER NOT NULL REFERENCES events (id) ON DELETE CASCADE,
    full_name     TEXT    NOT NULL CHECK (length(full_name) BETWEEN 3 AND 100),
    email         TEXT    NOT NULL CHECK (email = lower(email) AND email LIKE '%_@_%'),
    registered_at TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    -- Bir e-posta bir etkinliğe bir kez kaydolur. İndeks event_id ile başladığı için
    -- etkinliğin kayıtlarını sayarken ve listelerken de kullanılır.
    UNIQUE (event_id, email)
) STRICT;
