# Yayın (Cloudflare)

Site Cloudflare'in ücretsiz planında çalışıyor: https://etkinlik-kayit-sistemi.pages.dev

```
Tarayıcı -> pages.dev -> etkinlik-app (Flask + SQLite)
```

| Parça | Dosyalar | Ne yapar |
|---|---|---|
| Pages projesi `etkinlik-kayit-sistemi` | `cloudflare/pages/` | pages.dev adresi, gelen isteği uygulamaya iletir |
| Worker `etkinlik-app` | `cloudflare/wrangler.jsonc`, `src/worker.py` | Flask uygulamasını Durable Object içinde çalıştırır |

Durable Object, kodu ve SQLite veritabanını aynı yerde tutan tek bir nesne. Yerelde `data/events.db` ne işe yarıyorsa
canlıda onun veritabanı o işi görüyor. Yeni sürüm yüklenince kayıtlar silinmiyor. Veritabanının adı `_worker.js` içinde
(`etkinlikler`); bu ad değişirse site boş bir veritabanıyla açılır.

## Yeni sürüm yayınlama

PR main'e merge edilince [ci.yml](../.github/workflows/ci.yml) içindeki deploy işi kendiliğinden çalışır. Testler veya
Docker işi geçmezse başlamaz. Elle yayınlamak için `make deploy`.

İkisi de [deploy.sh](../cloudflare/deploy.sh) betiğini kullanır: paketleri indirir, uygulamayı ve pages.dev'i gönderir,
yeni commit `/health`'te görününce canlıda smoke test çalıştırır.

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
  7 gün saklanıyor. Metrics sekmesinde istek, hata ve CPU süresi var. Cloudflare kod çalışırken saati durdurduğu
  için loglardaki `duration_ms` canlıda hep 0 çıkıyor, süreler için Metrics'e bakılıyor.

## Uygunsuz etkinliği silme

Uygulamada silme yok. Gerekirse Cloudflare panelinde Durable Objects > `EtkinlikApp` > Data Studio açılır, nesne adı olarak
`etkinlikler` yazılır ve satır silinir. Önce o etkinliğin `registrations` satırları, sonra `events` satırı.

## Geri alma

Hatalı PR GitHub'daki Revert düğmesiyle geri alınıp yeniden yayınlanır. Acil durumda
`npx wrangler@4.176.0 rollback --name etkinlik-app` bir önceki sürüme döner. İkisi de kayıtları değiştirmez.
