"""Cloudflare girişi: aynı Flask uygulaması, kendi SQLite veritabanı olan bir Durable Object içinde çalışır.

Yerelde ve Docker'da bu dosya kullanılmaz, orada create_app() doğrudan çağrılır.
"""

from workers import DurableObject, Response, WorkerEntrypoint, wsgi

from etkinlik import create_app


class Rows(list):
    """sqlite3 cursor'ı gibi okunan sonuç listesi."""

    def fetchone(self):
        return self[0] if self else None

    def fetchall(self):
        return self


class Connection:
    """Uygulamanın kullandığı sqlite3 metotları, Durable Object'in SQLite'ı üzerinde."""

    def __init__(self, sql):
        self._sql = sql

    def execute(self, query, params=()):
        return Rows(self._sql.exec(query, *params).toArray())

    executescript = execute

    def close(self):
        pass  # bağlantıyı Cloudflare yönetiyor


class EtkinlikApp(DurableObject):
    def __init__(self, ctx, env):
        super().__init__(ctx, env)
        self.app = create_app(
            {
                "APP_ENV": "production",
                "SECRET_KEY": env.SECRET_KEY,
                "GIT_SHA": env.GIT_SHA,
                "SEED_DEMO_DATA": True,  # sadece veritabanı boşsa ekler
                "SEND_FILE_MAX_AGE_DEFAULT": 86400,  # CSS 1 gün önbellekte, adresi her sürümde değişiyor
                "DB_CONNECT": lambda: Connection(ctx.storage.sql),
            }
        )

    async def fetch(self, request):
        return await wsgi.fetch(self.app, request, self.env)


class Default(WorkerEntrypoint):
    # Cloudflare bir giriş sınıfı istiyor ama istekler buraya değil, pages.dev üzerinden EtkinlikApp'e geliyor
    async def fetch(self, request):
        return Response("Not found", status=404)
