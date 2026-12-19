"""Web arayüzü testleri."""

import re
from datetime import datetime

import pytest

from etkinlik import create_app, services
from etkinlik.config import DEFAULT_SECRET_KEY
from etkinlik.routes.web import event_status, tr_date

FORM = {
    "title": "Form ile Etkinlik",
    "location": "Salon A",
    "event_date": "2030-03-01T10:00",
    "capacity": "10",
}


def _past_event(conn):
    data = {
        "title": "Geçen Yılın Etkinliği",
        "location": "Salon",
        "event_date": "2020-01-01T10:00",
        "capacity": 5,
    }
    return services.create_event(conn, data, now=datetime(2019, 12, 1))


def test_ana_sayfa_yaklasanlari_gecmislerden_once_listeler(client, conn, make_event):
    """Yaklaşanlar üstte, geçmişler "Sona erdi" etiketiyle altta."""
    _past_event(conn)
    make_event(title="Gelecek Etkinlik")
    html = client.get("/").get_data(as_text=True)
    assert (
        html.index("Yaklaşan etkinlikler") < html.index("Gelecek Etkinlik") < html.index("Geçmiş etkinlikler")
    )
    assert html.index("Geçmiş etkinlikler") < html.index("Geçen Yılın Etkinliği")
    assert "Sona erdi" in html


def test_bos_arama_sonucu_mesaji(client):
    """Sonuç yoksa mesaj gösterilir."""
    assert "Aramanıza uyan etkinlik yok" in client.get("/?q=olmayan").get_data(as_text=True)


def test_form_ile_etkinlik_olusturma(client):
    """F1: Form sonrası detay sayfası açılır, tarih Türkçe yazılır."""
    response = client.post("/events/new", data=FORM, follow_redirects=True)
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Form ile Etkinlik" in html
    assert "1 Mart 2030" in html


def test_hatali_form_alan_altinda_hata_gosterir(client):
    """Hata mesajı ilgili alanın altında gösterilir (400)."""
    response = client.post("/events/new", data={"title": "", "capacity": "0"})
    html = response.get_data(as_text=True)
    assert response.status_code == 400
    assert "Etkinlik adı zorunludur." in html
    assert 'aria-invalid="true" aria-describedby="title-error"' in html


def test_form_ile_kayit_ve_iptal(client, make_event):
    """F3/F5: Formdan kayıt ve iptal."""
    event = make_event(capacity=1)
    url = f"/events/{event['id']}"
    html = client.post(
        f"{url}/register", data={"full_name": "Ayşe Yılmaz", "email": "ayse@ornek.com"}, follow_redirects=True
    )
    assert "Kaydınız alındı" in html.get_data(as_text=True)
    assert "Kontenjan dolu" in html.get_data(as_text=True)
    assert "Ayşe Y." in html.get_data(as_text=True)
    assert "Ayşe Yılmaz" not in html.get_data(as_text=True)  # listede tam ad görünmez

    form = {"full_name": "Ayşe Yılmaz", "email": "ayse@ornek.com"}
    html = client.post(f"{url}/cancel", data=form, follow_redirects=True)
    assert "Kaydınız iptal edildi" in html.get_data(as_text=True)


def test_dolu_etkinlikte_form_409_ve_log(client, make_event, register, caplog):
    """F4: Form açıkken kontenjan dolarsa kullanıcı nedenini görür, ret loga yazılır."""
    event = make_event(capacity=1)
    register(event["id"])
    form = {"full_name": "Veli Can", "email": "veli@ornek.com"}
    response = client.post(f"/events/{event['id']}/register", data=form)
    assert response.status_code == 409
    assert "Kontenjan dolu (1/1)" in response.get_data(as_text=True)
    assert "capacity_full" in [getattr(r, "error", None) for r in caplog.records]


@pytest.mark.parametrize("action", ["register", "cancel"])
def test_hatali_formda_yazilanlar_korunur(client, make_event, register, action):
    """Kayıt ve iptal formu hata verince yazılan ad silinmez, hata alanın altında çıkar."""
    event = make_event(capacity=5)
    register(event["id"])
    response = client.post(
        f"/events/{event['id']}/{action}", data={"full_name": "Zeynep Kurt", "email": "zeynep@"}
    )
    html = response.get_data(as_text=True)
    assert response.status_code == 400
    assert html.count('value="Zeynep Kurt"') == 1  # sadece gönderilen formda
    assert html.count('id="email-error"') == 1
    assert client.post(f"/events/999/{action}", data={}).status_code == 404


def test_csrf_tokeni_olmayan_form_reddedilir(app, client):
    """Formlar CSRF token ister; JSON API istemez."""
    app.config["CSRF_ENABLED"] = True
    response = client.post("/events/new", data=FORM)
    assert response.status_code == 400
    assert "Geçersiz veya süresi dolmuş form" in response.get_data(as_text=True)

    html = client.get("/events/new").get_data(as_text=True)
    token = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
    assert client.post("/events/new", data={**FORM, "csrf_token": token}).status_code == 302
    assert client.post("/api/events", json={**FORM}).status_code == 201


def test_404_sayfasi_turkce(client):
    """Olmayan sayfa ve etkinlikte Türkçe 404 sayfası."""
    response = client.get("/olmayan-sayfa")
    assert response.status_code == 404
    assert "Aradığınız sayfa bulunamadı." in response.get_data(as_text=True)
    assert client.get("/events/9999").status_code == 404


def test_guvenlik_basliklari_ve_request_id(client):
    """Yanıtlarda güvenlik başlıkları ve request id var."""
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
    assert len(response.headers["X-Request-ID"]) == 12


def test_sayfalarda_inline_stil_ve_script_yok(client, conn, make_event, register):
    """CSP yüzünden sayfalarda inline stil ve script olmamalı."""
    event = make_event()
    register(event["id"])
    past = _past_event(conn)
    urls = ["/", "/events/new", f"/events/{event['id']}", f"/events/{past['id']}", "/olmayan-sayfa"]
    pages = [client.get(url) for url in urls] + [client.post("/events/new", data={"title": "x"})]
    for response in pages:
        html = response.get_data(as_text=True)
        assert not re.search(r"style=|<script|<style|\son[a-z]+=", html), response.request.path


def test_turkce_tarih_filtresi():
    """Tarih filtresi Türkçe ay ve gün adı verir."""
    d = tr_date("2026-12-12T19:00")
    assert (d["date"], d["weekday"], d["time"]) == ("12 Aralık 2026", "Cumartesi", "19:00")


@pytest.mark.parametrize(
    ("registered", "capacity", "is_past", "expected"),
    [
        (7, 10, False, ("open", "3 yer var")),
        (8, 10, False, ("low", "Son 2 yer")),  # %80 dolu
        (10, 10, False, ("full", "Kontenjan dolu")),
        (10, 10, True, ("past", "Sona erdi")),
    ],
)
def test_etkinlik_durum_etiketi(registered, capacity, is_past, expected):
    """Kart etiketi doluluğa ve tarihe göre seçilir."""
    event = {
        "registered_count": registered,
        "capacity": capacity,
        "remaining_seats": capacity - registered,
        "is_full": registered >= capacity,
        "is_past": is_past,
    }
    assert event_status(event) == expected


@pytest.mark.parametrize("secret_key", [DEFAULT_SECRET_KEY, "", None])
def test_canlida_secret_key_verilmezse_acilmaz(secret_key):
    """Varsayılan anahtar depoda herkese açık, canlıda onunla (veya boş) açılmamalı."""
    with pytest.raises(RuntimeError, match="SECRET_KEY tanımlanmalı"):
        create_app({"APP_ENV": "production", "SECRET_KEY": secret_key})
