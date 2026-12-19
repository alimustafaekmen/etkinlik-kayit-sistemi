"""Demo verisi. SEED_DEMO_DATA=true ise ve veritabanı boşsa örnek etkinlikler eklenir.

Tarihler bugüne göre hesaplanıyor, kişiler hayali.
"""

import logging
import random
from datetime import timedelta

from .services.validation import DATE_FORMAT, fold, local_now

logger = logging.getLogger(__name__)

# fmt: off
FIRST_NAMES = ["Ayşe", "Mehmet", "Zeynep", "Can", "Elif", "Burak", "Selin", "Emre", "Deniz", "Kaan",
               "Ece", "Mert", "Melis", "Onur", "İrem", "Barış", "Nazlı", "Oğuz", "Defne", "Arda"]
LAST_NAMES = ["Yılmaz", "Kaya", "Demir", "Şahin", "Çelik", "Aydın", "Öztürk", "Arslan", "Doğan", "Koç",
              "Kurt", "Polat"]

# (bugüne göre gün, saat, kayıtlı kişi, ad, konum, kontenjan, açıklama), negatif gün = geçmiş etkinlik
DEMO_EVENTS = [
    (-4, 14, 26, "Python ile Web API Geliştirme", "Mühendislik Fakültesi, Lab 2", 30,
     "Flask ile adım adım bir REST API yazdık: yönlendirme, doğrulama, hata yönetimi ve pytest ile test."),
    (10, 14, 12, "Docker ile Konteyner Atölyesi", "Mühendislik Fakültesi, Lab 2", 12,
     "Dockerfile yazmaktan çok aşamalı imajlara kadar uygulamalı atölye. Kendi bilgisayarınızı getirin, "
     "Docker Desktop kurulu olsun."),
    (13, 19, 18, "GitHub Actions ile CI/CD", "Online (Zoom)", 20,
     "Her push'ta testleri çalıştıran, Docker imajı derleyen ve otomatik deploy yapan bir pipeline "
     "kuruyoruz."),
    (18, 18, 23, "Bulut Bilişime Giriş: Uygulamayı Yayına Alma", "Konferans Salonu", 40,
     "PaaS nedir, ne zaman tercih edilir? Küçük bir Flask uygulamasını ücretsiz bir bulut "
     "platformunda canlıya alıyoruz."),
    (25, 13, 38, "Yazılım Kariyer Günü", "Konferans Salonu", 150,
     "Sektörden mühendislerle staj, ilk iş başvurusu ve DevOps kariyeri üzerine panel ve soru-cevap."),
    (32, 10, 16, "24 Saatlik Hackathon", "Kütüphane Etkinlik Alanı", 60,
     "3-4 kişilik takımlarla kampüs sorunlarına çözüm üreten projeler geliştiriyoruz. Yemek ve "
     "mentor desteği bizden."),
]
# fmt: on


def seed_demo_data(conn) -> None:
    if conn.execute("SELECT 1 FROM events LIMIT 1").fetchone():
        return  # uygulama her açılışta çağırıyor, veri varsa dokunma
    names = [f"{first} {last}" for first in FIRST_NAMES for last in LAST_NAMES]
    for days, hour, registered, title, location, capacity, description in DEMO_EVENTS:
        start = (local_now() + timedelta(days=days)).replace(hour=hour, minute=0)
        # Servis geçmiş tarihli etkinliği kabul etmediği için doğrudan ekleniyor
        event = conn.execute(
            "INSERT INTO events (title, description, location, event_date, capacity) "
            "VALUES (?, ?, ?, ?, ?) RETURNING id",
            (title, description, location, start.strftime(DATE_FORMAT), capacity),
        ).fetchone()
        for name in random.Random(title).sample(names, registered):
            conn.execute(
                "INSERT INTO registrations (event_id, full_name, email) VALUES (?, ?, ?)",
                (event["id"], name, fold(name).replace(" ", ".") + "@example.com"),
            )
    logger.info("demo_data_seeded", extra={"events": len(DEMO_EVENTS)})
