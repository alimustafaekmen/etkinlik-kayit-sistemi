# Etkinlik Kayıt Sistemi

[![CI](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/actions/workflows/ci.yml/badge.svg)](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/actions/workflows/ci.yml)

Etkinlik Kayıt Sistemi, öğrenci ve kulüp etkinlikleri için kayıt alan bir web uygulamasıdır. YZM6443 Bulut ve DevOps dersinin
dönem projesi olarak hazırlanmıştır. Uygulama beş temel fonksiyondan oluşur. Projede görev takibi, sürüm kontrolü, otomatik
test, CI/CD, Docker, bulut dağıtımı ve izleme adımları uygulanmıştır.

- Canlı uygulama: https://etkinlik-kayit-sistemi.pages.dev
- Kanban panosu: https://github.com/users/alimustafaekmen/projects/1/views/2
- Çalıştırma ve DevOps rehberi: [docs/devops-rehberi.md](docs/devops-rehberi.md)

![Etkinlik listesi](docs/images/event-list.png)

Diğer ekranlar: [etkinlik detayı](docs/images/event-detail.png), [form kontrolü](docs/images/event-form-validation.png),
[telefon](docs/images/mobile-view.png)

## Hızlı başlangıç

```bash
git clone https://github.com/alimustafaekmen/etkinlik-kayit-sistemi.git
cd etkinlik-kayit-sistemi
```

Docker ile:

```bash
make up      # http://localhost:8000
make down    # kapatır, kayıtlar kalır
```

Docker olmadan (Python 3.12 veya üstü):

```bash
make run     # .venv oluşturur, paketleri kurar, uygulamayı açar
make test    # testleri çalıştırır
```

8000 portu doluysa sıradaki boş port seçilir ve adres ekrana yazılır. Windows komutları, hazır Docker imajı ve sorun giderme
adımları [DevOps rehberinde](docs/devops-rehberi.md) yer alır.

## DevOps ve bulut

```mermaid
flowchart LR
    A[Pull request] --> B[Test] --> C[Docker imajı<br>ve smoke test] --> D[main'e merge] --> E[Cloudflare'e<br>otomatik yayın] --> F[Canlı sitede<br>smoke test]
```

| Adım | Kullanılan araçlar | Bağlantı |
|---|---|---|
| Görev takibi | GitHub Projects | [Kanban panosu](https://github.com/users/alimustafaekmen/projects/1/views/2) |
| Sürüm kontrolü | Git, pull request, main koruması | [Merge edilen PR'lar](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/pulls?q=is%3Apr+is%3Amerged) |
| Test | pytest (72 test, %98 kapsam), Ruff, pip-audit | [tests/](tests) |
| CI/CD | GitHub Actions, Dependabot | [Çalışmalar](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/actions/workflows/ci.yml), [ci.yml](.github/workflows/ci.yml) |
| Konteyner | Docker, Docker Compose, GHCR | [Dockerfile](Dockerfile), [hazır imaj](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/pkgs/container/etkinlik-kayit-sistemi) |
| Bulut | Cloudflare Pages, Workers ve Durable Objects | [Yayın adımları](docs/deployment.md) |
| İzleme | JSON loglar, `/health`, `/metrics` | [/health](https://etkinlik-kayit-sistemi.pages.dev/health), [/metrics](https://etkinlik-kayit-sistemi.pages.dev/metrics) |

main dalı korumalıdır, testler ve Docker kontrolü başarılı olmadan merge yapılamaz. Canlı sitede Flask uygulaması ve SQLite
veritabanı Cloudflare'in ücretsiz planında birlikte çalışır. Yeni sürüm yüklendiğinde kayıtlar silinmez.

## Fonksiyonlar

| # | Fonksiyon | Web | API |
|---|---|---|---|
| F1 | Etkinlik oluşturma | `/events/new` | `POST /api/events` |
| F2 | Listeleme, arama, detay | `/`, `/events/<id>` | `GET /api/events?q=`, `GET /api/events/<id>` |
| F3 | Katılımcı kaydı | detay sayfası | `POST /api/events/<id>/registrations` |
| F4 | Kontenjan kontrolü | "Kontenjan dolu" etiketi | `409 capacity_full` |
| F5 | Kayıt iptali (e-posta ve ad soyad ile) | detay sayfası | `POST /api/events/<id>/registrations/cancel` |

### Fonksiyonel gereksinimler

- F1: Ad 3-120, konum 2-120, açıklama en fazla 1000 karakterdir. Tarih gelecekte, kontenjan 1-10.000 arasında olmalıdır.
  Hatalı alanlar ayrı ayrı gösterilir (400).
- F2: Etkinlikler tarihe göre sıralanır. Arama ad ve konumda yapılır, büyük/küçük harf ve Türkçe karakter farkı sonucu
  değiştirmez.
- F3: Aynı e-posta aynı etkinliğe ikinci kez kaydolamaz (409).
- F4: Kontenjan dolunca yeni kayıt alınmaz (409). Aynı anda gelen isteklerde de kontenjan aşılmaz.
- F5: E-posta ve ad soyad kayıttakiyle aynı olmalıdır (aksi hâlde 404). İptal edilen yer yeniden kayda açılır.

Ayrıntılar ve fonksiyonel olmayan gereksinimler [docs/requirements.md](docs/requirements.md) dosyasındadır.

## API örnekleri

```bash
curl -X POST http://localhost:8000/api/events -H 'Content-Type: application/json' \
  -d '{"title":"Kitap Sohbeti","location":"Kütüphane","event_date":"2030-01-15T14:00","capacity":2}'

# 8 yerine ilk isteğin yanıtındaki id yazılır
curl -X POST http://localhost:8000/api/events/8/registrations -H 'Content-Type: application/json' \
  -d '{"full_name":"Ayşe Yılmaz","email":"ayse@ornek.com"}'
```

Hatalı isteklerde `{"error": "...", "message": "..."}` döner. Bütün adresler [docs/architecture.md](docs/architecture.md)
dosyasındadır.

## Ayarlar

Ayarlar ortam değişkenlerinden okunur. Yerelde hiçbirinin verilmesi gerekmez.

| Değişken | Varsayılan | Açıklama |
|---|---|---|
| `SECRET_KEY` | geliştirme anahtarı | Oturum ve form güvenliği, canlıda zorunlu |
| `DATABASE_PATH` | `data/events.db` | SQLite dosyasının yolu |
| `SEED_DEMO_DATA` | `false` | `true` ise boş veritabanına örnek etkinlikler eklenir |
| `APP_ENV` | `development` | Canlıda `production` |
| `LOG_LEVEL` | `INFO` | Log seviyesi |

## Klasör yapısı

```
src/etkinlik/       uygulama
src/worker.py       uygulamanın Cloudflare'deki başlangıç dosyası
tests/              pytest testleri ve smoke test
cloudflare/         Cloudflare ayarları ve deploy betiği
docs/               rehber, gereksinimler, mimari, yayın, git akışı, haftalık ilerleme
kanban/             kart listesi ve haftalık pano görüntüleri
.github/            CI, Dependabot, kart ve PR şablonu
requirements.txt    uygulamanın paketleri (requirements-dev.txt: test ve lint)
pyproject.toml      pytest ve Ruff ayarları
Dockerfile, docker-compose.yml, Makefile
```

Diğer dokümanlar: [mimari ve veri modeli](docs/architecture.md), [yayın](docs/deployment.md),
[git akışı](docs/git-workflow.md), [haftalık ilerleme](docs/weekly-progress.md), [Kanban](kanban/README.md).

## Bilinen sınırlamalar

- Kullanıcı girişi yoktur, siteyi açan herkes etkinlik oluşturabilir. Bu nedenle katılımcı listesinde soyadlar kısaltılır,
  kayıt iptalinde e-posta ve ad soyad birlikte istenir.
- E-posta bildirimi yoktur.
- Oluşturulan etkinlik sonradan düzenlenemez ve silinemez.
