"""F1 etkinlik oluşturma ve F2 listeleme testleri."""

import pytest

from etkinlik.errors import ValidationError
from etkinlik.services.events import validate_event

VALID = {"title": "Tiyatro Provası", "location": "Salon", "event_date": "2030-01-15T14:30", "capacity": "20"}


def test_etkinlik_olusturma_201_ve_doluluk_bilgisi(client):
    response = client.post("/api/events", json=VALID)
    assert response.status_code == 201
    event = response.get_json()["event"]
    assert event["title"] == "Tiyatro Provası"
    assert event["registered_count"] == 0
    assert event["remaining_seats"] == 20
    assert response.headers["Location"] == f"/api/events/{event['id']}"


def test_ayni_form_iki_kez_gelirse_tek_etkinlik_olusur(client):
    """Düğmeye çift tıklanınca form iki kez gönderiliyor, etkinlik de silinemiyor."""
    first, second = (client.post("/api/events", json=VALID).get_json()["event"]["id"] for _ in range(2))
    assert first == second
    other_day = client.post("/api/events", json={**VALID, "event_date": "2030-01-22T14:30"})
    assert other_day.get_json()["event"]["id"] != first


def test_dogrulama_metni_temizler_ve_kontenjani_sayiya_cevirir():
    cleaned = validate_event({**VALID, "title": "  Tiyatro Provası  "})
    assert cleaned["title"] == "Tiyatro Provası"
    assert cleaned["capacity"] == 20


def test_aciklamadaki_satir_sonu_tek_karakter_sayilir():
    """F1: Tarayıcı satır sonunu iki karakter (CRLF) gönderir, 1000 sınırı buna takılmasın."""
    text = "a" * 499 + "\r\n" + "b" * 500
    assert validate_event({**VALID, "description": text})["description"] == text.replace("\r\n", "\n")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "ab"),  # en az 3 karakter
        ("location", ""),
        ("event_date", "yarın"),
        ("event_date", "2020-01-01T10:00"),  # geçmiş tarih
        ("capacity", "0"),
        ("capacity", "on"),
        ("event_date", "9999-12-31T23:59-10:00"),  # saat dilimi çevrilirken taşıyor, 500 değil 400
        ("title", "Ad\x00min"),  # NUL karakteri
        ("title", "Ad\ud83dmin"),  # yarım emoji
    ],
)
def test_gecersiz_alan_alan_bazli_hata_verir(field, value):
    with pytest.raises(ValidationError) as exc_info:
        validate_event({**VALID, field: value})
    assert field in exc_info.value.details


def test_api_gecersiz_veride_400_doner(client):
    body = client.post("/api/events", json={"title": ""}).get_json()
    assert body["error"] == "validation_error"
    assert {"title", "location", "event_date", "capacity"} <= set(body["details"])
    assert client.post("/api/events", data="json değil", content_type="text/plain").status_code == 400


def test_saat_dilimli_tarih_uygulama_saatine_cevrilir(make_event):
    """F1: 14:30 UTC, İstanbul saatiyle 17:30 olarak saklanır."""
    assert make_event(event_date="2030-01-15T14:30Z")["event_date"] == "2030-01-15T17:30"


def test_liste_tarihe_gore_sirali_ve_kalan_yer_dogru(client, make_event, register):
    later = make_event(title="Sonraki", event_date="2031-01-01T10:00")
    first = make_event(title="İlk", event_date="2030-01-01T10:00", capacity=3)
    register(first["id"])

    body = client.get("/api/events").get_json()
    assert body["count"] == 2
    assert [e["id"] for e in body["events"]] == [first["id"], later["id"]]
    assert body["events"][0]["remaining_seats"] == 2


@pytest.mark.parametrize(
    ("query", "titles"),
    [
        ("tiyatro", ["Tiyatro Provası"]),
        ("AMFİ", ["Bahar Şenliği"]),  # konumda da arar
        ("şenliği", ["Bahar Şenliği"]),
        ("SENLIGI", ["Bahar Şenliği"]),  # Türkçe karakter yazmadan
        ("ÖĞRENCİ", ["Tiyatro Provası"]),
        ("%", []),
        ("a" * 100, []),
    ],
)
def test_arama_buyuk_kucuk_harf_ve_turkce_karakter_ayirmaz(client, make_event, query, titles):
    """F2: ?q= ad veya konumda arar."""
    make_event(title="Tiyatro Provası", location="Öğrenci Merkezi")
    make_event(title="Bahar Şenliği", location="Amfi")
    events = client.get("/api/events", query_string={"q": query}).get_json()["events"]
    assert [e["title"] for e in events] == titles


def test_detay_katilimci_listesinde_soyad_kisaltilir_eposta_gorunmez(client, make_event, register):
    event = make_event()
    register(event["id"])
    body = client.get(f"/api/events/{event['id']}").get_json()
    assert body["event"]["registered_count"] == 1
    assert body["registrations"][0]["full_name"] == "Ali V."
    assert "email" not in body["registrations"][0]


def test_olmayan_etkinlik_404_json(client):
    assert client.get("/api/events/9999").get_json()["error"] == "not_found"
    for event_id in (2**53 - 1, 2**63):  # çok büyük sayıda da 500 değil 404
        assert client.get(f"/api/events/{event_id}").status_code == 404
    response = client.get("/api/olmayan")
    assert response.status_code == 404
    assert response.get_json()["error"] == "not_found"
