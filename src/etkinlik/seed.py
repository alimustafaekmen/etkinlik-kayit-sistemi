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
    (-4, 17, 14, "Satranç Turnuvası", "Öğrenci Merkezi, Kantin Üstü", 16,
     "Beş tur oynadık, ilk üçe kitap hediye ettik. Bir sonraki turnuva bahar döneminde."),
    (10, 18, 12, "Tiyatro Provası: Keşanlı Ali Destanı", "Kültür Merkezi, Prova Salonu", 12,
     "Bahar gösterisi için ilk okuma provası. Daha önce sahneye çıkmış olmanız gerekmiyor, rolleri birlikte "
     "dağıtacağız."),
    (11, 17, 13, "Kitap Sohbeti: Kürk Mantolu Madonna", "Kütüphane, Grup Odası 2", 15,
     "Kitabı bitirmiş olmanız şart değil. Sevdiğiniz bir cümleyle gelin, çay bizden."),
    (17, 19, 46, "Film Gecesi: Babam ve Oğlum", "Konferans Salonu", 80,
     "Filmden sonra isteyenlerle kısa bir sohbet yapacağız. Patlamış mısırınızı getirin."),
    (19, 18, 17, "Akustik Müzik Buluşması", "Öğrenci Merkezi, Kafeterya", 30,
     "Enstrümanı olan getirsin, olmayan dinlemeye gelsin. Sahne herkese açık."),
    (22, 9, 16, "Belgrad Ormanı Yürüyüşü", "Buluşma yeri: Ana Kapı", 25,
     "Yaklaşık 8 km, sakin tempolu bir yürüyüş. Spor ayakkabı, su ve sandviç yeter."),
    (24, 18, 4, "İngilizce Konuşma Saati", "Yabancı Diller, Z-04", 10,
     "Seviye fark etmez, hata yapmak serbest. Her hafta farklı bir konu seçip bir saat konuşuyoruz."),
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
