# Mimari ve Veri Modeli

## Genel yapı

Uygulama tek bir Flask uygulaması. Proje küçük olduğu için mikroservis yerine katmanlı bir yapı seçtim:

- `routes/`: HTML sayfaları (`web.py`), JSON API (`api.py`), `/health` ve `/metrics` (`health.py`)
- `services/`: iş kuralları (etkinlik, kayıt, doğrulama)
- `db.py`: SQLite bağlantısı. Yerelde, testlerde, Docker'da ve Render'da aynı veritabanı kullanılır.

İş kuralları route'lardan ayrı olduğu için tek başına test edilebilir.

```mermaid
flowchart LR
    U[Tarayıcı / curl] --> R[Render]
    R --> G[Gunicorn]
    G --> W[routes/web.py]
    G --> A[routes/api.py]
    G --> H[routes/health.py]
    W --> S[services]
    A --> S
    H --> S
    S --> D[db.py]
    D --> Q[(SQLite)]
```

Uygulama Docker konteynerinde Gunicorn ile çalışıyor. Ayarlar ortam değişkenlerinden okunuyor, böylece aynı imaj
yerelde, CI'da ve Render'da çalışıyor.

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
- Girdiler önce `services/validation.py` içinde kontrol ediliyor ve kullanıcıya Türkçe mesaj dönüyor. Aynı sınırlar
  tabloda `CHECK` olarak da var, uygulama dışından yazılan hatalı satır da kabul edilmiyor.
- `event_date` etkinliğin duvar saati olduğu için İstanbul saatiyle, `created_at` ve `registered_at` UTC olarak
  saklanıyor.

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
| GET | `/metrics` | İstek sayıları | 200 |

## Kontenjan aşımı nasıl önleniyor

Son bir yer kalmışken iki kişi aynı anda kayıt olmaya çalışırsa ikisi de "yer var" görüp kaydolabilir. Bunu önlemek
için sayma ve ekleme işlemini tek transaction içinde yapıyorum. SQLite'ta `BEGIN IMMEDIATE` ile yazma kilidi
baştan alınıyor, aynı anda gelen ikinci kayıt ilki bitene kadar bekliyor.

Kilit alındıktan sonra etkinliğin var olup olmadığı, tarihinin geçip geçmediği, e-postanın daha önce kaydolup
kaydolmadığı ve kontenjan kontrol ediliyor. Yer varsa kayıt ekleniyor, yoksa `409 capacity_full` dönüyor. Bu durum
aynı anda çok sayıda istek gönderen bir testle kontrol edilir.
