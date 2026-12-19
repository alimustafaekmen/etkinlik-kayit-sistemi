"""Demo verisi. SEED_DEMO_DATA=true ise ve veritabanı boşsa örnek etkinlikler eklenir.

Tarihler bugüne göre hesaplanıyor, kişiler hayali.
"""

import logging
import random
from datetime import timedelta
from itertools import product

from .services import create_event, register_participant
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
    if conn.execute("SELECT COUNT(*) AS n FROM events").fetchone()["n"] > 0:
        return  # uygulama her açılışta çağırıyor, veri varsa dokunma
    service_logger = logging.getLogger("etkinlik.services")
    service_logger.setLevel(logging.WARNING)  # her demo kaydı için ayrı log satırı yazılmasın
    for index, (days, hour, registered, title, location, capacity, description) in enumerate(DEMO_EVENTS):
        start = (local_now() + timedelta(days=days)).replace(hour=hour, minute=0)
        # Servis geçmiş tarihi reddettiği için "şu an" olarak etkinlikten bir gün öncesini veriyorum
        now = start - timedelta(days=1)
        data = {"title": title, "location": location, "capacity": capacity, "description": description}
        event = create_event(conn, {**data, "event_date": start.strftime(DATE_FORMAT)}, now=now)
        for person in _people(registered, seed=index):
            register_participant(conn, event["id"], person, now=now)
    service_logger.setLevel(logging.NOTSET)
    # Geçmiş etkinliğin kayıtları etkinlikten sonra görünmesin diye hepsi bir hafta öncesine alınıyor
    for table, column in (("events", "created_at"), ("registrations", "registered_at")):
        conn.execute(f"UPDATE {table} SET {column} = strftime('%Y-%m-%dT%H:%M:%SZ', {column}, '-7 days')")
    logger.info("demo_data_seeded", extra={"events": len(DEMO_EVENTS)})


def _people(count: int, seed: int) -> list[dict]:
    """Her çalıştırmada aynı çıkan hayali katılımcılar."""
    names = random.Random(seed).sample(list(product(FIRST_NAMES, LAST_NAMES)), count)
    domains = ["example.com", "ornek.com"]
    return [
        {
            "full_name": f"{first} {last}",
            "email": fold(f"{first}.{last}@{domains[i % 2]}"),
        }
        for i, (first, last) in enumerate(names)
    ]
