# Mimari ve Veri Modeli

## Genel yapı

Proje küçük olduğu için mikroservis kullanmadım, tek bir Flask uygulaması yazdım. Kod üç bölüme ayrılıyor:

- `routes/`: HTML sayfaları (`web.py`), JSON API (`api.py`), `/health` ve `/metrics` (`health.py`)
- `services/`: iş kuralları (etkinlik, kayıt, doğrulama)
- `db.py`: SQLite bağlantısı ve transaction

İş kuralları ayrı dosyalarda olduğu için sayfalardan bağımsız test edilebiliyor. Uygulamanın çalıştığı ortamlar:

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

Ayarlar yerelde ve Docker'da ortam değişkenlerinden, Cloudflare'de Worker ayarlarından okunuyor.

## Bulut platformu

İlk planım Render kullanmaktı. Render'ın ücretsiz planında disk kalıcı değil. Yeni sürüm yüklenince, uygulama yeniden
başlayınca veya 15 dakika istek gelmeyip uykuya geçince SQLite dosyası siliniyor. Cloudflare'in ücretsiz planında Flask
Python Workers ile çalışıyor ve Durable Object içindeki SQLite verileri silinmiyor. Bu nedenle Cloudflare'i seçtim.

| | Render (ücretsiz) | Cloudflare (ücretsiz) |
|---|---|---|
| Kayıtlar | Yeniden başlatmada siliniyor | Kalıcı |
| Boşta kalınca | Uyuyor, ilk açılış yaklaşık 1 dakika | İlk istek yaklaşık 0,2 saniye (ölçtüm) |
| Veritabanı | Ayrı servis gerekiyor | Uygulamanın yanında SQLite |

Cloudflare'de Docker imajı kullanılmıyor. İmaj CI'da derlenip test ediliyor, GHCR'ye gönderiliyor ve yerelde `make up` ile
çalıştırılıyor. Merge edilen değişiklikler testlerden geçince GitHub Actions ile Cloudflare'e yükleniyor.
Yayın adımları [deployment.md](deployment.md) dosyasında.

## Veri modeli

Veritabanında `events` ve `registrations` adında iki tablo var. Bir etkinliğin birden fazla kaydı olabilir, her kayıt bir
etkinliğe aittir. Tanımlar [schema.sql](../src/etkinlik/schema.sql) dosyasında.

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

- `UNIQUE (event_id, email)` sayesinde aynı e-posta aynı etkinliğe iki kez kaydolamıyor. SQLite bunun için bir indeks
  oluşturuyor ve kayıtları sayarken de onu kullanıyor, ayrıca indeks eklemedim.
- Kayıtlı kişi sayısı için ayrı bir sütun yok, `COUNT` ile hesaplanıyor.
- Formdan gelen bilgiler önce `services/validation.py` içinde kontrol ediliyor ve hata varsa Türkçe mesaj dönüyor.
  Uzunluk, tarih biçimi ve kontenjan sınırları tabloda `CHECK` olarak da tanımlı. E-postanın biçimini uygulama kontrol
  ediyor.
- `event_date` İstanbul saatiyle, `created_at` ve `registered_at` UTC olarak saklanıyor.
- Migration aracı kullanmadım. `schema.sql` tablolar yoksa oluşturuyor, var olan tabloyu değiştirmiyor. Sonradan sütun
  eklenirse veritabanında `ALTER TABLE` çalıştırmak gerekir. Yerelde `data/events.db` silinip yeniden de oluşturulabilir.

## API

Web sayfalarındaki işlemler JSON API ile de yapılabiliyor.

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
için boş yer kontrolü ve kayıt tek işlemde yapılıyor:

- Yerelde ve Docker'da işlem `BEGIN IMMEDIATE` ile başlıyor. Bu komut veritabanını yazmaya kilitliyor, ikinci kayıt
  birincinin bitmesini bekliyor.
- Cloudflare'de veritabanına sadece bir Durable Object erişiyor. Kayıt kodunda `await` olmadığı için bir kayıt bitmeden
  diğeri başlamıyor, kilit kullanmaya gerek yok.

Kayıt sırasında etkinliğin var olup olmadığına, tarihine, e-postanın daha önce kaydolup kaydolmadığına ve boş yere
bakılıyor. Yer yoksa `409 capacity_full` dönüyor. `tests/test_registrations.py` içindeki bir test aynı anda 12 istek
göndererek bunu kontrol ediyor. Siteyi yayına almadan önce Cloudflare'deki bir deneme adresinde 4 kişilik etkinliğe aynı
anda 40 istek de gönderdim ve 4 kayıt alındı.
