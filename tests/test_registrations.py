"""F3 kayıt, F4 kontenjan ve F5 iptal testleri."""

import threading
from datetime import datetime

import pytest

from etkinlik import services
from etkinlik.errors import ValidationError


def test_kayit_201_ve_kalan_yer(make_event, register):
    """F3: Kayıttan sonra kalan yer bir azalır."""
    event = make_event(capacity=3)
    response = register(event["id"], full_name="Ayşe Yılmaz", email="ayse@ornek.com")
    assert response.status_code == 201
    registration = response.get_json()["registration"]
    assert registration["full_name"] == "Ayşe Yılmaz"
    assert registration["remaining_seats"] == 2


def test_ayni_eposta_ikinci_kez_kaydolamaz(make_event, register):
    """F3: Büyük/küçük harf farkı aynı e-posta sayılır (409)."""
    event = make_event(capacity=5)
    assert register(event["id"], email="ali@ornek.com").status_code == 201
    response = register(event["id"], email=" ALI@ornek.com ")
    assert response.status_code == 409
    assert response.get_json()["error"] == "duplicate_registration"


def test_gecersiz_katilimci_bilgisi_400(client, make_event):
    """F3: Kısa ad ve hatalı e-posta alan bazlı hata verir."""
    event = make_event()
    response = client.post(
        f"/api/events/{event['id']}/registrations", json={"full_name": "A", "email": "gecersiz"}
    )
    assert response.status_code == 400
    assert set(response.get_json()["details"]) == {"full_name", "email"}


def test_kontenjan_dolunca_409_capacity_full(client, make_event, register):
    """F4: Kontenjan aşılamaz."""
    event = make_event(capacity=2)
    assert register(event["id"], email="bir@ornek.com").status_code == 201
    assert register(event["id"], email="iki@ornek.com").status_code == 201

    response = register(event["id"], email="uc@ornek.com")
    assert response.status_code == 409
    assert response.get_json()["error"] == "capacity_full"
    detail = client.get(f"/api/events/{event['id']}").get_json()["event"]
    assert (detail["registered_count"], detail["is_full"]) == (2, True)


def test_ayni_anda_gelen_kayitlar_kontenjani_asamaz(app, make_event):
    """F4: Aynı anda gelen 12 istekten sadece 3'ü kabul edilir."""
    event = make_event(capacity=3)
    barrier = threading.Barrier(12)
    statuses = []

    def worker(i):
        client = app.test_client()
        barrier.wait()
        response = client.post(
            f"/api/events/{event['id']}/registrations",
            json={"full_name": f"Kişi {i}", "email": f"k{i}@ornek.com"},
        )
        statuses.append(response.status_code)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(12)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert sorted(statuses) == [201] * 3 + [409] * 9
    assert app.test_client().get(f"/api/events/{event['id']}").get_json()["event"]["registered_count"] == 3


def test_gecmis_etkinlige_kayit_yapilamaz(conn):
    """F3: Tarihi geçmiş etkinliğe kayıt reddedilir."""
    data = {"title": "Geçmiş Etkinlik", "location": "Salon", "event_date": "2020-01-01T10:00", "capacity": 10}
    event = services.create_event(conn, data, now=datetime(2019, 12, 1))
    with pytest.raises(ValidationError, match="Tarihi geçmiş"):
        services.register_participant(conn, event["id"], {"full_name": "Ali Veli", "email": "ali@ornek.com"})


def test_iptal_yer_acar(client, make_event, register):
    """F5: İptal edilince boşalan yere yeni kişi kaydolabilir."""
    event = make_event(capacity=1)
    register(event["id"], email="ali@ornek.com")
    assert register(event["id"], email="veli@ornek.com").status_code == 409

    response = client.post(
        f"/api/events/{event['id']}/registrations/cancel",
        json={"email": "ali@ornek.com", "full_name": "Ali Veli"},
    )
    assert response.status_code == 200
    assert register(event["id"], email="veli@ornek.com").status_code == 201


def test_olmayan_kaydi_iptal_404(client, make_event):
    """F5: Kaydı olmayan e-posta 404, boş alanlar 400 döner."""
    event = make_event()
    url = f"/api/events/{event['id']}/registrations/cancel"
    assert client.post(url, json={"email": "yok@ornek.com", "full_name": "Yok Kişi"}).status_code == 404
    assert client.post(url, json={}).get_json()["details"] == {
        "email": "E-posta zorunludur.",
        "full_name": "Ad soyad zorunludur.",
    }


def test_iptal_ad_soyad_da_tutmali(client, make_event, register):
    """F5: Doğru e-posta + yanlış ad ile kayıtsız e-posta aynı 404 mesajını alır."""
    event = make_event()
    register(event["id"], full_name="Ayşe Yılmaz", email="ayse@ornek.com")
    url = f"/api/events/{event['id']}/registrations/cancel"

    wrong = client.post(url, json={"email": "ayse@ornek.com", "full_name": "Başka Biri"})
    missing = client.post(url, json={"email": "yok@ornek.com", "full_name": "Ayşe Yılmaz"})
    assert wrong.status_code == missing.status_code == 404
    assert wrong.get_json()["message"] == missing.get_json()["message"]


@pytest.mark.parametrize("typed", ["irem ışık", "İREM IŞIK", "Irem  Isik"])
def test_iptalde_harf_buyuklugu_ve_turkce_karakter_farki_onemsiz(client, make_event, register, typed):
    """F5: Kişi adını nasıl yazarsa yazsın kendi kaydını iptal edebilir."""
    event = make_event()
    register(event["id"], full_name="İrem Işık", email="irem@ornek.com")
    url = f"/api/events/{event['id']}/registrations/cancel"
    assert client.post(url, json={"email": "irem@ornek.com", "full_name": typed}).status_code == 200


def test_gecmis_etkinlikte_iptal_yapilamaz(conn):
    """F5: Etkinlik tarihi geçince kayıt iptal edilemez (katılım geçmişi değişmesin)."""
    data = {"title": "Geçmiş Etkinlik", "location": "Salon", "event_date": "2020-01-01T10:00", "capacity": 10}
    event = services.create_event(conn, data, now=datetime(2019, 12, 1))
    person = {"full_name": "Ali Veli", "email": "ali@ornek.com"}
    services.register_participant(conn, event["id"], person, now=datetime(2019, 12, 2))
    with pytest.raises(ValidationError, match="Tarihi geçmiş"):
        services.cancel_registration(conn, event["id"], person["email"], person["full_name"])
    assert services.get_event(conn, event["id"])["registered_count"] == 1
