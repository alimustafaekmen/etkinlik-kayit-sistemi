# Yayın (Cloudflare)

Site Cloudflare'in ücretsiz planında çalışıyor: https://etkinlik-kayit-sistemi.pages.dev

```
Tarayıcı -> pages.dev -> etkinlik-app (Flask + SQLite)
```

| Parça | Dosyalar | Ne yapar |
|---|---|---|
| Pages projesi `etkinlik-kayit-sistemi` | `cloudflare/pages/` | pages.dev adresi, gelen isteği uygulamaya iletir |
| Worker `etkinlik-app` | `cloudflare/wrangler.jsonc`, `src/worker.py` | Flask uygulamasını Durable Object içinde çalıştırır |

Durable Object, uygulamanın ve SQLite veritabanının birlikte çalıştığı bir Cloudflare nesnesi. Yerelde kayıtlar
`data/events.db` dosyasında, canlıda bu nesnenin veritabanında duruyor. Yeni sürüm yüklenince kayıtlar silinmiyor. Nesnenin
adı (`etkinlikler`) `_worker.js` dosyasında yazıyor. Bu ad değiştirilirse site boş bir veritabanıyla açılır.

## Yeni sürüm yayınlama

PR main'e merge edilince [ci.yml](../.github/workflows/ci.yml) içindeki deploy işi otomatik çalışır. Testler veya
Docker işi geçmezse deploy başlamaz. Elle yayınlamak için `make deploy` kullanılabilir.

İki yöntem de [deploy.sh](../cloudflare/deploy.sh) betiğini çalıştırır. Betik paketleri indirir, uygulamayı Cloudflare'e
gönderir, `/health` adresinde yeni commit görününce canlı sitede smoke test yapar.

GitHub'ın Cloudflare'e bağlanması için `production` ortamında iki secret var: `CLOUDFLARE_API_TOKEN` (sadece Workers ve
Pages düzenleme yetkisi) ve `CLOUDFLARE_ACCOUNT_ID`. Bu ortam sadece main'den kullanılabiliyor.

Aynı ortamı önce yerelde denemek için (Cloudflare hesabı gerekmez):

```bash
bash cloudflare/deploy.sh yerel
```

## İlk kurulum (bir kez)

Gerekenler: uv, Node ve ücretsiz bir Cloudflare hesabı. Node sadece Cloudflare'in komut satırı aracı wrangler için
gerekiyor, uygulamada kullanılmıyor.

```bash
npx wrangler@4.176.0 login
npx wrangler@4.176.0 secret put SECRET_KEY --name etkinlik-app   # uzun rastgele bir değer
make deploy
```

`SECRET_KEY` Cloudflare'de gizli değişken olarak duruyor, depoda yok.

## İzleme

- `/health`: veritabanı durumu ve yayındaki commit. Veritabanı okunamazsa 503 döner.
- `/metrics`: etkinlik, kayıt ve dolu etkinlik sayısı.
- Loglar: Cloudflare panelinde Workers > `etkinlik-app` > Logs. `request_id` veya `capacity_full` ile aranabiliyor,
  7 gün saklanıyor. Cloudflare kod çalışırken saati durdurduğu için `duration_ms` canlıda hep 0 çıkıyor.
- İstek ve hata sayısı: Durable Objects > `EtkinlikApp` > Metrics. İstekler pages.dev'den doğrudan bu nesneye geldiği
  için `etkinlik-app`'in kendi istek sayısı boş görünüyor.

## Veriler ve yedek

| Ortam | Veritabanı | Ne zaman silinir |
|---|---|---|
| Yerel | `data/events.db` | Dosya elle silinirse |
| Docker | `etkinlik-kayit-sistemi-data` volume'ü, `/app/data/events.db` | `docker compose down -v` ile. `make down` silmez |
| Canlı | Durable Object'in SQLite'ı | Nesne Cloudflare'den silinirse. Yeni sürüm ve yeniden başlatma silmez |

Docker'daki veritabanının yedeği ve geri yüklenmesi:

```bash
docker compose cp web:/app/data/events.db ~/yedek.db
docker compose exec -T web sh -c 'rm -f data/events.db && cat > data/events.db' < ~/yedek.db
docker compose restart
```

Canlıda Data Studio'da `SELECT * FROM events` ve `SELECT * FROM registrations` sonuçları saklanır.

## Uygunsuz etkinliği silme

Uygulamada silme yok. Gerekirse Cloudflare panelinde Durable Objects > `EtkinlikApp` > Data Studio açılır, nesne adı olarak
`etkinlikler` yazılır ve satır silinir. Önce o etkinliğin `registrations` satırları, sonra `events` satırı.

## Geri alma

Hatalı PR GitHub'daki Revert düğmesiyle geri alınıp yeniden yayınlanır. Acil durumda
`cd cloudflare && npx wrangler@4.176.0 rollback` bir önceki sürüme döner. İkisi de kayıtları değiştirmez.
