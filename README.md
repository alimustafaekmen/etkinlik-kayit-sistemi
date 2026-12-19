# Etkinlik Kayıt Sistemi

[![CI](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/actions/workflows/ci.yml/badge.svg)](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/actions/workflows/ci.yml)

YZM6443 Bulut ve DevOps dersi için hazırladığım dönem projesi. Tiyatro provası, kitap sohbeti, yürüyüş gibi öğrenci ve
kulüp etkinlikleri için kayıt toplayan küçük bir Flask uygulaması. Projede Kanban, Git, test, CI/CD, Docker, bulut ve
izleme adımlarını uyguladım.

- Canlı uygulama: https://etkinlik-kayit-sistemi.pages.dev
- Kanban panosu: https://github.com/users/alimustafaekmen/projects/1/views/2

Kullandığım teknolojiler: Python, Flask, SQLite, pytest, Docker, GitHub Actions, Cloudflare.

![Etkinlik listesi](docs/images/event-list.png)

Diğer ekranlar: [etkinlik detayı](docs/images/event-detail.png), [form kontrolü](docs/images/event-form-validation.png),
[telefon](docs/images/mobile-view.png)

## Fonksiyonlar

| # | Fonksiyon | Web | API |
|---|---|---|---|
| F1 | Etkinlik oluşturma | `/events/new` | `POST /api/events` |
| F2 | Listeleme, arama, detay | `/`, `/events/<id>` | `GET /api/events?q=`, `GET /api/events/<id>` |
| F3 | Katılımcı kaydı | detay sayfası | `POST /api/events/<id>/registrations` |
| F4 | Kontenjan kontrolü | "Kontenjan dolu" etiketi | `409 capacity_full` |
| F5 | Kayıt iptali (e-posta ve ad soyad ile) | detay sayfası | `POST /api/events/<id>/registrations/cancel` |

## Fonksiyonel gereksinimler

- F1: Ad, konum, gelecekte bir tarih ve 1-10.000 arası kontenjan zorunlu. Hatalı alanlar ayrı ayrı gösterilir.
- F2: Etkinlikler tarihe göre sıralanır, kalan yer görünür. Ad veya konuma göre arama yapılabilir.
- F3: Ad soyad ve e-posta ile kayıt olunur. Aynı e-posta aynı etkinliğe ikinci kez kaydolamaz.
- F4: Kontenjan dolunca yeni kayıt alınmaz, aynı anda gelen isteklerde de kontenjan aşılmaz.
- F5: Kayıttaki e-posta ve ad soyadla iptal edilir, yer yeniden boşalır.

Ayrıntılar ve diğer gereksinimler (test, güvenlik, izleme) [docs/requirements.md](docs/requirements.md) dosyasında.

## Çalıştırma

Yerelde ([uv](https://docs.astral.sh/uv/) gerekiyor, macOS'ta `brew install uv`):

```bash
git clone https://github.com/alimustafaekmen/etkinlik-kayit-sistemi.git
cd etkinlik-kayit-sistemi
make setup   # .venv oluşturur, paketleri kurar
make run     # uygulamayı örnek verilerle açar, Ctrl+C ile kapanır
make test    # testler ve kapsam
```

Docker ile:

```bash
make up      # http://localhost:8000
make down    # durdurur, veriler kalır
```

8000 doluysa sıradaki boş port seçilir ve adres ekrana yazılır. Bütün komutlar için `make help`.

### Ayarlar

Ortam değişkenlerinden okunuyor. Yerelde hiçbirini vermek gerekmiyor.

| Değişken | Varsayılan | Açıklama |
|---|---|---|
| `SECRET_KEY` | geliştirme anahtarı | Oturum ve form güvenliği, canlıda zorunlu |
| `DATABASE_PATH` | `data/events.db` | SQLite dosyasının yolu |
| `SEED_DEMO_DATA` | `false` | `true` ise boş veritabanına örnek etkinlikler eklenir |
| `APP_ENV` | `development` | Canlıda `production` |
| `LOG_LEVEL` | `INFO` | Log seviyesi |

## API örnekleri

```bash
curl -X POST http://localhost:8000/api/events -H 'Content-Type: application/json' \
  -d '{"title":"Kitap Sohbeti","location":"Kütüphane","event_date":"2027-01-15T14:00","capacity":2}'

# yanıttaki id ile
curl -X POST http://localhost:8000/api/events/8/registrations -H 'Content-Type: application/json' \
  -d '{"full_name":"Ayşe Yılmaz","email":"ayse@ornek.com"}'
```

Hatalı isteklerde `{"error": "...", "message": "..."}` döner. Bütün adresler [docs/architecture.md](docs/architecture.md)
dosyasında.

## CI/CD

Pull request açılınca ve main güncellenince [ci.yml](.github/workflows/ci.yml) çalışıyor:

1. Ruff, pytest (kapsam en az %80 olmalı) ve pip-audit (açık bulursa sadece uyarı verir)
2. Docker imajı derlenir ve konteynerde smoke test yapılır. main'de imaj GHCR'ye gönderilir
3. main'de ilk iki iş geçerse uygulama Cloudflare'e yüklenir ve canlı sitede smoke test yapılır

main dalı korumalı, CI geçmeden merge yapılamıyor.

## Yayın

Site Cloudflare'in ücretsiz planında çalışıyor. Flask uygulaması ve SQLite veritabanı bir Durable Object içinde, yeni sürüm
yüklenince kayıtlar silinmiyor. Yayınlama, izleme, yedek ve geri alma adımları [docs/deployment.md](docs/deployment.md) dosyasında.

## Klasör yapısı

```
src/etkinlik/       uygulama
src/worker.py       uygulamanın Cloudflare'deki başlangıç dosyası
tests/              pytest testleri ve smoke test
cloudflare/         Cloudflare ayarları ve deploy betiği
docs/               gereksinimler, mimari, yayın, git akışı, haftalık ilerleme
kanban/             kart listesi ve haftalık pano görüntüleri
.github/            CI, Dependabot, kart ve PR şablonu
requirements.txt    uygulamanın paketleri (requirements-dev.txt: test ve lint)
pyproject.toml      pytest ve Ruff ayarları
Dockerfile, docker-compose.yml, Makefile
```

Diğer dokümanlar: [mimari ve veri modeli](docs/architecture.md), [git akışı](docs/git-workflow.md),
[haftalık ilerleme](docs/weekly-progress.md), [Kanban](kanban/README.md).

## Bilinen sınırlamalar

- Kullanıcı girişi yok, siteyi açan herkes etkinlik oluşturabiliyor. Bu nedenle katılımcı listesinde soyadlar kısaltılıyor,
  kayıt iptalinde de e-posta ile ad soyad birlikte isteniyor.
- E-posta bildirimi yok.
- Oluşturulan etkinlik sonradan düzenlenemiyor ve silinemiyor.
