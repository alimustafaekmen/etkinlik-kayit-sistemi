"""Veritabanı bağlantısı (SQLite)."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from flask import Flask, current_app, g

SCHEMA_PATH = Path(__file__).parent / "schema.sql"

Connection = sqlite3.Connection


def _dict_row(cursor, values):
    return {column[0]: value for column, value in zip(cursor.description, values, strict=True)}


def connect(path: str) -> Connection:
    # autocommit açık, yazma işlemleri transaction() ile yapılıyor
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, isolation_level=None, timeout=5)
    conn.row_factory = _dict_row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def transaction(conn: Connection):
    if not isinstance(conn, sqlite3.Connection):
        # Cloudflare: Durable Object bir isteği bitirmeden diğerine geçmez, kilide gerek yok
        yield
        return
    # BEGIN IMMEDIATE yazma kilidini baştan alır, aynı anda gelen kayıtlar kontenjanı aşamaz
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.execute("COMMIT")
    except BaseException:
        conn.execute("ROLLBACK")
        raise


def get_db() -> Connection:
    """İstek başına bir bağlantı."""
    if "db" not in g:
        open_db = current_app.config.get("DB_CONNECT")  # Cloudflare'de src/worker.py veriyor
        g.db = open_db() if open_db else connect(current_app.config["DATABASE_PATH"])
    return g.db


def close_db(_exc=None) -> None:
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_schema(conn: Connection) -> None:
    """Tabloları yoksa oluşturur."""
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def init_app(app: Flask) -> None:
    app.teardown_appcontext(close_db)
    with app.app_context():
        conn = get_db()
        init_schema(conn)
        if app.config["SEED_DEMO_DATA"]:
            from .seed import seed_demo_data

            seed_demo_data(conn)
