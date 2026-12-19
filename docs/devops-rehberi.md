# DevOps Rehberi

Bu rehber projeyi indiren kişinin uygulamayı kendi bilgisayarında çalıştırması, testleri denemesi ve CI/CD ile bulut
tarafını incelemesi için hazırlanmıştır.

| Konu | Dosya | Nasıl görülür |
|---|---|---|
| Docker | [Dockerfile](../Dockerfile), [docker-compose.yml](../docker-compose.yml) | `make up`, `make status` |
| Testler | [tests/](../tests) | `make test` |
| CI/CD | [ci.yml](../.github/workflows/ci.yml) | [Actions sayfası](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/actions/workflows/ci.yml) |
| Docker imajı | GHCR | [Paket sayfası](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/pkgs/container/etkinlik-kayit-sistemi) |
| Bulut | [cloudflare/](../cloudflare), [worker.py](../src/worker.py) | [Canlı site](https://etkinlik-kayit-sistemi.pages.dev), `make live` |
| İzleme | [health.py](../src/etkinlik/routes/health.py) | [/health](https://etkinlik-kayit-sistemi.pages.dev/health), [/metrics](https://etkinlik-kayit-sistemi.pages.dev/metrics) |

## Projeyi indirme

```bash
git clone https://github.com/alimustafaekmen/etkinlik-kayit-sistemi.git
cd etkinlik-kayit-sistemi
```

Uygulamayı açmanın üç yolu vardır. Hepsinde veritabanı ve örnek etkinlikler ilk açılışta kendiliğinden oluşur.

| Yol | Gereken | Ne zaman uygun |
|---|---|---|
| 1. Docker | Docker Desktop | En kolay yol. Python kurmaya gerek yoktur |
| 2. `.venv` | Python 3.12 veya üstü | Kodu değiştirmek veya testleri çalıştırmak için |
| 3. Hazır imaj | Docker Desktop | Kodu indirmeden denemek için |

`make` komutu macOS'ta geliştirici araçlarıyla (`xcode-select --install`), Linux'ta `make` paketiyle gelir. `make` yoksa
bölümlerin altında verilen uzun komutlar kullanılabilir.

## 1. Docker ile çalıştırma

Docker Desktop açıkken:

```bash
make up       # imajı derler, konteyneri başlatır, adresi yazar
make status   # durumu gösterir, "healthy" yazmalıdır
make smoke    # sayfaların açıldığını kontrol eder
make logs     # logları gösterir, Ctrl+C ile çıkılır
make down     # kapatır, kayıtlar silinmez
```

`make` olmadan:

```bash
docker compose up --build --detach --wait
docker compose ps
docker compose down
```

Uygulama http://localhost:8000 adresinde açılır. `make up`, 8000 portu doluysa sıradaki boş portu seçer.

Kayıtlar `etkinlik-kayit-sistemi-data` adlı volume'de tutulur. Konteyner silinip yeniden oluşturulsa da kayıtlar kalır.
`docker compose down -v` ise bu volume'ü, yani Docker'daki bütün kayıtları siler. Sadece baştan başlamak için kullanılır.

## 2. `.venv` ile çalıştırma

```bash
make run
```

Bu komut ilk çalıştırmada `.venv` klasörünü oluşturur, paketleri kurar ve uygulamayı açar. Paket listesi değişirse kurulumu
kendiliğinden yeniler. Bilgisayarda [uv](https://docs.astral.sh/uv/) varsa o kullanılır ve Python 3.14 gerekirse indirilir.
Yoksa `python3 -m venv` ve `pip` ile kurulum yapılır.

`make` olmadan, macOS ve Linux'ta:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
SEED_DEMO_DATA=true .venv/bin/flask --app src/etkinlik run --port 8000
```

Windows'ta (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
$env:SEED_DEMO_DATA = "true"
.venv\Scripts\flask --app src/etkinlik run --port 8000
```

Uygulama http://localhost:8000 adresinde açılır. Port doluysa `--port` ile başka bir port verilir, örneğin `--port 8080`.

Uygulamanın paketleri [requirements.txt](../requirements.txt), test araçları [requirements-dev.txt](../requirements-dev.txt)
dosyasındadır. Docker imajına sadece `requirements.txt` kurulur.

## 3. Hazır imajı çalıştırma

main dalındaki her sürümün imajı CI'da test edilip GitHub'ın imaj deposuna (GHCR) yüklenir. Projeyi indirmeden şöyle
çalıştırılır:

```bash
docker run --rm --platform linux/amd64 -p 8000:8000 -e APP_ENV=development -e SEED_DEMO_DATA=true ghcr.io/alimustafaekmen/etkinlik-kayit-sistemi:latest
```

Uygulama http://localhost:8000 adresinde açılır, Ctrl+C ile kapatılır. 8000 portu doluysa `-p 8080:8000` yazılır ve
http://localhost:8080 adresi kullanılır.

İmaj `linux/amd64` için derlendiğinden Apple Silicon Mac'lerde `--platform` seçeneği gereklidir. Bu yöntemde volume
kullanılmadığı için konteyner kapanınca kayıtlar silinir.

## Testler

| Komut | Ne yapar |
|---|---|
| `make test` | 72 testi çalıştırır ve kapsamı gösterir (en az %80 olmalıdır) |
| `make lint` | Kod stilini Ruff ile kontrol eder |
| `make check` | Stil kontrolü, testler, Docker ve smoke testi sırayla çalıştırır |

`make check`, CI'daki ana kontrollerin bilgisayardaki karşılığıdır. Pull request açmadan önce çalıştırmak yeterlidir.

`make` olmadan, 2. bölümdeki kurulumdan sonra testler `.venv/bin/pytest --cov` komutuyla, Windows'ta
`.venv\Scripts\pytest --cov` komutuyla çalıştırılır.

## CI/CD

```mermaid
flowchart LR
    A[Pull request] --> B[Test]
    B --> C[Docker imajı<br>ve smoke test]
    C --> D[main'e merge]
    D --> E[Test ve Docker<br>yeniden çalışır]
    E --> F[İmaj GHCR'ye<br>yüklenir]
    F --> G[Cloudflare'e<br>yayınlanır]
    G --> H[Canlı sitede<br>smoke test]
```

| İş | Adımlar | Ne zaman çalışır |
|---|---|---|
| Lint ve otomatik testler | Ruff, pytest, pip-audit (açık bulursa sadece uyarır) | Her pull request'te ve main'de |
| Docker image build ve smoke test | İmaj derlenir, konteyner açılır, sayfalar kontrol edilir. main'de imaj GHCR'ye yüklenir | Her pull request'te ve main'de |
| Cloudflare'e deploy | Uygulama yüklenir, yeni sürüm `/health` adresinde beklenir, canlı sitede smoke test yapılır | Sadece main'de |

İlk iki iş başarılı olmadan merge yapılamaz. Bunun bir örneği [PR #54](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/pull/54)
sayfasındadır: test deneme amacıyla bozulmuş, merge engellenmiş ve PR kapatılmıştır.

Projeyi fork eden kişinin önce kendi deposundaki Actions sekmesinden workflow'ları açması gerekir. Test ve Docker işleri için
başka bir ayar gerekmez. Deploy işi ise Cloudflare bilgileri olmadığı için fork'ta başarısız olur.

## Bulut ve izleme

```bash
make live     # /health, /metrics ve sayfaları canlı sitede kontrol eder
```

- `/health`: veritabanının durumunu ve yayındaki commit'i gösterir.
- `/metrics`: etkinlik, kayıt ve dolu etkinlik sayılarını gösterir.
- Loglar JSON biçimindedir. Docker'da `make logs` ile, `make run` kullanıldığında terminalde, canlıda Cloudflare panelinde
  görülür.

Cloudflare'de Docker imajı kullanılmaz. Aynı Flask kodu Python Workers ile çalışır. Yayınlama, yedek alma ve geri alma adımları
[deployment.md](deployment.md) dosyasındadır. `make deploy` Cloudflare hesabı gerektirir, projeyi denemek için kullanılmaz.

## Sorun giderme

| Sorun | Çözüm |
|---|---|
| `Cannot connect to the Docker daemon` | Docker Desktop açılır ve komut tekrarlanır |
| `port is already allocated` | Başka bir port verilir: `make up PORT=8080`. `make` yoksa `PORT=8080 docker compose up --build --detach --wait`, PowerShell'de önce `$env:PORT = "8080"` |
| `Python 3.12 veya daha yeni bir sürüm gerekiyor` | Yeni bir Python veya uv kurulur ya da Docker kullanılır |
| `.venv/bin/flask: No such file or directory` | Kurulum yarıda kalmıştır, `make setup` çalıştırılır |
| `no matching manifest for linux/arm64` | `docker run` komutuna `--platform linux/amd64` eklenir |
| Konteyner `healthy` olmuyor | `make logs` ile hata mesajına bakılır |

Bütün komutlar `make help` ile listelenir.
