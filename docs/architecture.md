# Mimari ve Veri Modeli

## Genel yapı

Proje küçük ölçekli olduğu için mikroservis yerine tek bir Flask uygulaması tercih edilmiştir. Kod üç bölüme ayrılır:

- `routes/`: HTML sayfaları (`web.py`), JSON API (`api.py`), `/health` ve `/metrics` (`health.py`)
- `services/`: iş kuralları (etkinlik, kayıt, doğrulama)
- `db.py`: SQLite bağlantısı ve transaction

Güvenlik başlıkları ve CSRF koruması `security.py`, JSON loglar `logging_config.py` dosyasındadır.

İş kuralları ayrı dosyalarda tutulduğu için sayfalardan bağımsız olarak test edilebilir. Uygulamanın çalıştığı ortamlar:

```mermaid
flowchart LR
    T[Tarayıcı / curl] --> P[pages.dev]
    T --> L[localhost:8000]
    P --> F1
    L --> F2
    subgraph canli["Canlı: Durable Object (src/worker.py)"]
        F1[Flask: routes, services, db.py] --> Q1[(SQLite)]
    end
    subgraph yerel["Yerel ve CI: Docker + Gunicorn veya make run"]
        F2[Flask: aynı uygulama kodu] --> Q2[(data/events.db)]
    end
```

Ayarlar yerelde ve Docker'da ortam değişkenlerinden, Cloudflare'de Worker ayarlarından okunur.

## Bulut platformu

Planlama aşamasında Render düşünülmüştür. Render'ın ücretsiz planında disk kalıcı değildir. Yeni sürüm yüklendiğinde,
uygulama yeniden başladığında veya 15 dakika istek gelmeyip uykuya geçtiğinde SQLite dosyası silinir. Cloudflare'in ücretsiz
planında ise Flask, Python Workers ile çalışır ve Durable Object içindeki SQLite verileri korunur. Bu nedenle Cloudflare tercih
edilmiştir.

| | Render (ücretsiz) | Cloudflare (ücretsiz) |
|---|---|---|
| Kayıtlar | Yeniden başlatmada silinir | Kalıcı |
| Boşta kalınca | Uykuya geçer, ilk açılış yaklaşık 1 dakika | İlk istek yaklaşık 0,2 saniye (ölçülen değer) |
| Veritabanı | Ayrı servis gerekir | Uygulamanın yanında SQLite |

Cloudflare'de Docker imajı kullanılmaz. İmaj CI'da derlenip test edilir, GHCR'ye gönderilir ve yerelde `make up` ile
çalıştırılır. Merge edilen değişiklikler testlerden geçtikten sonra GitHub Actions ile Cloudflare'e yüklenir.
Çalıştırma adımları [devops-rehberi.md](devops-rehberi.md), yayın adımları [deployment.md](deployment.md) dosyasındadır.

## Veri modeli

Veritabanında `events` ve `registrations` adında iki tablo vardır. Bir etkinliğin birden fazla kaydı olabilir, her kayıt bir
etkinliğe aittir. Tanımlar [schema.sql](../src/etkinlik/schema.sql) dosyasındadır.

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

- `UNIQUE (event_id, email)` kuralı, aynı e-postanın aynı etkinliğe iki kez kaydolmasını engeller. SQLite bu kural için bir
  indeks oluşturur ve kayıtları sayarken de aynı indeksi kullanır. Bu nedenle ayrıca indeks tanımlanmamıştır.
- Kayıtlı kişi sayısı için ayrı bir sütun yoktur, sayı `COUNT` ile hesaplanır.
- Formdan gelen bilgiler önce `services/validation.py` içinde kontrol edilir ve hata varsa Türkçe mesaj döner. Uzunluk,
  tarih biçimi ve kontenjan sınırları tabloda `CHECK` ile de tanımlıdır. E-postanın biçimi ayrıntılı olarak
  uygulamada doğrulanır, tabloda küçük harf ve `@` kuralı `CHECK` ile kontrol edilir.
- `event_date` İstanbul saatiyle, `created_at` ve `registered_at` UTC olarak saklanır.
- Migration aracı kullanılmamıştır. `schema.sql`, tablolar yoksa bunları oluşturur, var olan tabloyu değiştirmez. Sonradan
  sütun eklenirse veritabanında `ALTER TABLE` çalıştırmak gerekir. Yerelde `data/events.db` silinip yeniden de oluşturulabilir.

## API

Web sayfalarındaki işlemler JSON API ile de yapılabilir.

| Metot | Yol | Ne yapar | Dönüş kodları |
|---|---|---|---|
| GET | `/api/events?q=` | Etkinlik listesi ve arama | 200 |
| POST | `/api/events` | Etkinlik oluşturur | 201, 400 |
| GET | `/api/events/<id>` | Etkinlik detayı | 200, 404 |
| POST | `/api/events/<id>/registrations` | Kayıt olur | 201, 400, 404, 409 |
| POST | `/api/events/<id>/registrations/cancel` | Kaydı iptal eder | 200, 400, 404 |
| GET | `/health` | Uygulama ve veritabanı durumu | 200, 503 |
| GET | `/metrics` | Etkinlik, kayıt ve dolu etkinlik sayısı | 200 |

## Kontenjan kontrolü

Son bir yer kaldığında iki kişi aynı anda kayıt olmaya çalışırsa ikisi de kaydolabilir ve kontenjan aşılır. Bunu önlemek
için boş yer kontrolü ve kayıt tek işlemde yapılır:

- Yerelde ve Docker'da işlem `BEGIN IMMEDIATE` ile başlar. Bu komut veritabanını yazmaya kilitler, ikinci kayıt
  birincinin bitmesini bekler.
- Cloudflare'de veritabanına sadece bir Durable Object erişir. Kayıt kodunda `await` olmadığı için bir kayıt bitmeden
  diğeri başlamaz, ayrıca kilit gerekmez.

Kayıt sırasında etkinliğin varlığı, tarihi, e-postanın daha önce kaydolup kaydolmadığı ve boş yer kontrol edilir. Yer yoksa
`409 capacity_full` döner. `tests/test_registrations.py` içindeki bir test aynı anda 12 istek göndererek bu durumu
doğrular. Uygulama Cloudflare'e taşınmadan önce ayrı bir deneme adresinde 4 kişilik etkinliğe aynı anda 40 istek
gönderilmiş ve 4 kayıt alınmıştır.
