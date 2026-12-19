# Mimari ve Veri Modeli

## Genel yapı

Uygulama tek bir Flask uygulaması. Proje küçük olduğu için mikroservis yerine katmanlı bir yapı seçtim:

- `routes/`: HTML sayfaları (`web.py`), JSON API (`api.py`), `/health` ve `/metrics` (`health.py`)
- `services/`: iş kuralları (etkinlik, kayıt, doğrulama)
- `db.py`: SQLite bağlantısı ve transaction

İş kuralları route'lardan ayrı olduğu için tek başına test edilebilir. Aynı kod iki ortamda çalışıyor:

```mermaid
flowchart LR
    subgraph canli["Canlı (Cloudflare)"]
        P[pages.dev] --> DO[Durable Object<br>src/worker.py]
    end
    subgraph yerel["Yerel ve CI"]
        G[Flask veya<br>Docker + Gunicorn]
    end
    T[Tarayıcı / curl] --> P
    T --> G
    DO --> F[Flask: routes, services, db.py]
    G --> F
    F --> Q1[(Durable Object SQLite)]
    F --> Q2[(events.db dosyası)]
```

Ayarlar koddan ayrı: yerelde ve Docker'da ortam değişkenlerinden, Cloudflare'de Worker ayarlarından geliyor.

## Bulut platformu

Başta Render düşünüyordum. Ücretsiz planında disk kalıcı değil: deploy, yeniden başlatma ve 15 dakika istek gelmeyince
uyku sonrası SQLite dosyası siliniyor. Cloudflare'in ücretsiz planında Python Workers Flask'ı doğrudan çalıştırıyor,
Durable Object içindeki SQLite da kalıcı. Bu yüzden Cloudflare'i seçtim.

| | Render (ücretsiz) | Cloudflare (ücretsiz) |
|---|---|---|
| Kayıtlar | Yeniden başlatmada siliniyor | Kalıcı |
| Boşta kalınca | Uyuyor, ilk açılış yaklaşık 1 dakika | İlk istek yaklaşık 0,2 saniye (ölçtüm) |
| Veritabanı | Ayrı servis gerekiyor | Uygulamanın yanında SQLite |

Docker imajı da duruyor: CI'da derlenip test ediliyor, GHCR'ye gönderiliyor ve `make up` ile her bilgisayarda
çalışıyor. Merge edilen her değişiklik testlerden geçince GitHub Actions ile Cloudflare'e otomatik yükleniyor.
Yayın adımları [deployment.md](deployment.md) dosyasında.

## Veri modeli

İki tablo var: `events` ve `registrations`. Bir etkinliğin sıfır veya daha çok kaydı olur, her kayıt tek bir etkinliğe
aittir. Tanımlar [schema.sql](../src/etkinlik/schema.sql) dosyasında.

```mermaid
erDiagram
    events ||--o{ registrations : "kayıtları"
    events {
        INTEGER id PK
        TEXT title "3-120 karakter"
        TEXT description "en fazla 1000 karakter"
        TEXT location "2-120 karakter"
        TEXT event_date "İstanbul saati, 2026-12-27T14:00"
        INTEGER capacity "1-10000"
        TEXT created_at "UTC"
    }
    registrations {
        INTEGER id PK
        INTEGER event_id FK "events.id"
        TEXT full_name "3-100 karakter"
        TEXT email "küçük harf, event_id ile birlikte UNIQUE"
        TEXT registered_at "UTC"
    }
```

- `UNIQUE (event_id, email)` aynı e-postanın aynı etkinliğe iki kez kaydolmasını veritabanında da engelliyor. SQLite
  bunun için oluşturduğu indeksi etkinliğin kayıtlarını sayarken de kullandığı için ayrıca indeks eklemedim.
- Kayıtlı sayısını ayrı bir sütunda tutmadım, her seferinde `COUNT` ile hesaplanıyor. Böylece sayı ile gerçek kayıtlar
  birbirinden ayrı düşemiyor.
- Girdiler önce `services/validation.py` içinde kontrol ediliyor ve kullanıcıya Türkçe mesaj dönüyor. Uzunluk, tarih
  biçimi ve kontenjan sınırları tabloda `CHECK` olarak da var. E-postanın biçimini uygulama kontrol ediyor.
- `event_date` etkinliğin yapılacağı saat olduğu için İstanbul saatiyle, `created_at` ve `registered_at` UTC olarak
  saklanıyor.
- Ayrı bir migration aracı kullanmadım. `schema.sql` sadece olmayan tabloyu oluşturur. Sütun eklenirse var olan
  veritabanında önce `ALTER TABLE` çalıştırmak gerekir, yerelde `data/events.db` silinip yeniden oluşturulabilir.

## API

Web sayfalarının yanında aynı işlemler JSON API olarak da var.

| Metot | Yol | Ne yapar | Dönüş kodları |
|---|---|---|---|
| GET | `/api/events?q=` | Etkinlik listesi ve arama | 200 |
| POST | `/api/events` | Etkinlik oluşturur | 201, 400 |
| GET | `/api/events/<id>` | Etkinlik detayı | 200, 404 |
| POST | `/api/events/<id>/registrations` | Kayıt olur | 201, 400, 404, 409 |
| POST | `/api/events/<id>/registrations/cancel` | Kaydı iptal eder | 200, 400, 404 |
| GET | `/health` | Uygulama ve veritabanı durumu | 200, 503 |
| GET | `/metrics` | Etkinlik, kayıt ve dolu etkinlik sayısı | 200 |

## Kontenjan aşımı nasıl önleniyor

Son bir yer kalmışken iki kişi aynı anda kayıt olmaya çalışırsa ikisi de "yer var" görüp kaydolabilir. Bunu önlemek
için sayma ve ekleme işlemi bölünmeden yapılıyor:

- SQLite dosyasında `BEGIN IMMEDIATE` yazma kilidini baştan alıyor, ikinci kayıt ilki bitene kadar bekliyor.
- Cloudflare'de veritabanına tek bir Durable Object erişiyor. Kayıt kodunda `await` olmadığı için nesne bir kaydı
  bitirmeden diğerine geçmiyor, ayrıca kilide gerek kalmıyor.

Sırayla etkinliğin var olup olmadığı, tarihi, e-postanın daha önce kaydolup kaydolmadığı ve kontenjan kontrol ediliyor.
Yer varsa kayıt ekleniyor, yoksa `409 capacity_full` dönüyor. `tests/test_registrations.py` bunu aynı anda gelen 12
istekle deniyor. Canlıya geçmeden önce Cloudflare'deki bir deneme adresinde 4 kişilik etkinliğe aynı anda 40 istek
gönderdim, tam 4 kayıt kabul edildi.
