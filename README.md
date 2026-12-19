# Etkinlik Kayıt Sistemi

[![CI](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/actions/workflows/ci.yml/badge.svg)](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/actions/workflows/ci.yml)

YZM6443 Bulut ve DevOps dersi için hazırladığım dönem projesi. Etkinlik oluşturma, katılımcı kaydı ve kontenjan
kontrolü yapan küçük bir Flask uygulaması. Uygulamayı bilerek basit tuttum; asıl amaç Kanban, Git, test, CI/CD,
Docker, bulut ve izleme adımlarını uygulamaktı.

- Canlı uygulama: https://etkinlik-kayit-sistemi.pages.dev
- Kanban panosu: https://github.com/users/alimustafaekmen/projects/1/views/2

Kullandığım teknolojiler: Python 3.14, Flask, SQLite, pytest, Ruff, uv, Docker, GitHub Actions, Cloudflare.

![Etkinlik listesi](docs/images/event-list.png)

## Fonksiyonlar

| # | Fonksiyon | Web | API |
|---|---|---|---|
| F1 | Etkinlik oluşturma | `/events/new` | `POST /api/events` |
| F2 | Listeleme, arama, detay | `/`, `/events/<id>` | `GET /api/events?q=`, `GET /api/events/<id>` |
| F3 | Katılımcı kaydı | detay sayfası | `POST /api/events/<id>/registrations` |
| F4 | Kontenjan kontrolü | "Kontenjan dolu" etiketi | `409 capacity_full` |
| F5 | Kayıt iptali (e-posta ve ad soyad ile) | detay sayfası | `POST /api/events/<id>/registrations/cancel` |

Kuralların tamamı [docs/requirements.md](docs/requirements.md) dosyasında.

## Çalıştırma

Yerelde (macOS):

```bash
brew install uv
git clone https://github.com/alimustafaekmen/etkinlik-kayit-sistemi.git
cd etkinlik-kayit-sistemi
make setup   # .venv oluşturur, paketleri kurar
make run     # http://127.0.0.1:8000
make test    # testler ve kapsam
```

Docker ile:

```bash
make up      # http://localhost:8000
make down    # durdurur, veriler volume'da kalır
```

8000 doluysa sıradaki boş port seçilir ve adres ekrana yazılır. Diğer komutlar için `make help`.

`docker compose down -v` volume'ü, yani yereldeki bütün kayıtları siler.

### Ortam değişkenleri

| Değişken | Varsayılan | Açıklama |
|---|---|---|
| `SECRET_KEY` | `dev-secret-degistirin` | Oturum ve CSRF anahtarı, `production`'da zorunlu |
| `DATABASE_PATH` | `data/events.db` | SQLite dosyasının yolu |
| `SEED_DEMO_DATA` | `false` | `true` ise boş veritabanına örnek etkinlikler eklenir |
| `APP_ENV` | `development` | Docker imajında `production` |
| `LOG_LEVEL` | `INFO` | Log seviyesi |

Örnek dosya: [.env.example](.env.example)

## API örnekleri

```bash
curl -X POST http://localhost:8000/api/events -H 'Content-Type: application/json' \
  -d '{"title":"Git Atölyesi","location":"Lab 2","event_date":"2027-01-15T14:00","capacity":2}'

# yanıttaki id ile
curl -X POST http://localhost:8000/api/events/7/registrations -H 'Content-Type: application/json' \
  -d '{"full_name":"Ayşe Yılmaz","email":"ayse@ornek.com"}'

curl -X POST http://localhost:8000/api/events/7/registrations/cancel -H 'Content-Type: application/json' \
  -d '{"full_name":"Ayşe Yılmaz","email":"ayse@ornek.com"}'
```

Hatalı isteklerde `{"error": "...", "message": "..."}` döner.

## CI

Her pull request'te ve main'de [ci.yml](.github/workflows/ci.yml) çalışır:

- Ruff, pytest (en az %80 kapsam) ve pip-audit
- Docker build ve çalışan konteynerde smoke test, main'de imaj GHCR'ye gönderilir
- Cloudflare sürümünün yerel ortamda smoke ve yarış testi

main korumalı, CI geçmeden merge yapılamıyor.

## Yayın

Site Cloudflare'in ücretsiz planında: Flask uygulaması kendi SQLite veritabanıyla bir Durable Object içinde çalışıyor,
kayıtlar kalıcı. Kurulum, deploy, izleme ve geri alma adımları [docs/deployment.md](docs/deployment.md) dosyasında.

## Klasör yapısı

```
src/etkinlik/     uygulama (routes, services, templates, static, db.py, schema.sql)
tests/            pytest testleri
src/worker.py     aynı uygulamanın Cloudflare girişi
cloudflare/       pages.dev adresinin ayarları
docs/             gereksinimler, mimari, yayın, git akışı, haftalık ilerleme
kanban/           görev listesi (tasks.csv) ve haftalık pano görüntüleri
scripts/          smoke test, yarış testi, deploy ve teslim betikleri
.github/          CI, Dependabot, PR ve issue şablonları
pyproject.toml    bağımlılıklar ve araç ayarları (sürümler uv.lock'ta)
wrangler.jsonc    Cloudflare Worker ayarları (araç sürümü package-lock.json'da)
Dockerfile, docker-compose.yml, Makefile
```

Diğer dokümanlar: [mimari ve veri modeli](docs/architecture.md), [git akışı](docs/git-workflow.md),
[haftalık ilerleme](docs/weekly-progress.md), [Kanban](kanban/README.md).

## Bilinen sınırlamalar

- Kullanıcı girişi yok, herkes etkinlik oluşturabilir. Bu yüzden katılımcı listesinde soyadın sadece ilk harfi var ve
  iptal için e-posta ile ad soyad birlikte isteniyor.
- E-posta gönderilmiyor, oluşturulan etkinlik sonradan düzenlenemiyor.
