# Yayın (Cloudflare)

Site Cloudflare'in ücretsiz planında çalışır: https://etkinlik-kayit-sistemi.pages.dev

```
Tarayıcı -> pages.dev -> etkinlik-app (Flask + SQLite)
```

| Parça | Dosyalar | Ne yapar |
|---|---|---|
| Pages projesi `etkinlik-kayit-sistemi` | `cloudflare/pages/` | pages.dev adresi, gelen isteği uygulamaya iletir |
| Worker `etkinlik-app` | `cloudflare/wrangler.jsonc`, `src/worker.py` | Flask uygulamasını Durable Object içinde çalıştırır |

Durable Object, uygulamanın ve SQLite veritabanının birlikte çalıştığı bir Cloudflare nesnesidir. Kayıtlar yerelde
`data/events.db` dosyasında, canlıda bu nesnenin veritabanında tutulur. Yeni sürüm yüklenince silinmez. Nesnenin adı
(`etkinlikler`) `_worker.js` dosyasında tanımlıdır. Bu ad değiştirilirse site boş bir veritabanıyla açılır.

## Yeni sürüm yayınlama

PR main'e merge edilince [ci.yml](../.github/workflows/ci.yml) içindeki deploy işi otomatik çalışır. Testler veya
Docker işi geçmezse deploy başlamaz. Elle yayınlamak için `make deploy` kullanılabilir.

İki yöntem de [deploy.sh](../cloudflare/deploy.sh) betiğini çalıştırır. Betik paketleri indirir, uygulamayı Cloudflare'e
gönderir, `/health` adresinde yeni commit görününce canlı sitede smoke test yapar.

GitHub'ın Cloudflare'e bağlanması için `production` ortamında iki secret tanımlıdır: `CLOUDFLARE_API_TOKEN` (sadece Workers ve
Pages düzenleme yetkisi) ve `CLOUDFLARE_ACCOUNT_ID`. Bu ortam sadece main dalından kullanılabilir.

Aynı ortamı önce yerelde denemek için (uv ve Node gerekir, Cloudflare hesabı gerekmez):

```bash
bash cloudflare/deploy.sh yerel
```

## İlk kurulum (bir kez)

Gerekenler: uv, Node ve ücretsiz bir Cloudflare hesabı. Node sadece Cloudflare'in komut satırı aracı wrangler için
gereklidir, uygulamada kullanılmaz.

```bash
npx wrangler@4.176.0 login
npx wrangler@4.176.0 secret put SECRET_KEY --name etkinlik-app   # uzun rastgele bir değer
make deploy
```

`SECRET_KEY` Cloudflare'de gizli değişken olarak saklanır, depoda bulunmaz.

## İzleme

- `/health`: veritabanı durumu ve yayındaki commit. Veritabanı okunamazsa 503 döner.
- `/metrics`: etkinlik, kayıt ve dolu etkinlik sayısı.
- Loglar: Cloudflare panelinde Workers > `etkinlik-app` > Observability. `request_id` veya `capacity_full` ile aranabilir,
  7 gün saklanır. `duration_ms` alanı isteğin süresidir. Cloudflare güvenlik nedeniyle kod çalışırken saati ilerletmediği
  için bu değer canlıda 0 görünür.
- İstek ve hata sayısı: Durable Objects > `EtkinlikApp` > Metrics. `etkinlik-app`
  Worker'ının istek sayısı boş görünür, çünkü istekler pages.dev'den doğrudan Durable Object'e gider.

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

Canlı veritabanının yedeği için Data Studio'da `SELECT * FROM events` ve `SELECT * FROM registrations` sorgularının sonuçları
dışa aktarılır.

## Veritabanından elle etkinlik silme

Uygulamada etkinlik silme özelliği yoktur. Gerekirse Cloudflare panelinde Durable Objects > `EtkinlikApp` > Data Studio
açılır ve nesne adı olarak `etkinlikler` yazılır. Önce o etkinliğin `registrations` satırları, sonra `events` satırı silinir.

## Geri alma

Hatalı PR, GitHub'daki Revert düğmesiyle açılan yeni bir PR ile geri alınır. Bu PR merge edilince sitenin önceki hâli
otomatik yayınlanır. Acil durumda `cd cloudflare && npx wrangler@4.176.0 rollback` komutu Worker'ı (`etkinlik-app`) bir
önceki sürüme döndürür. `cloudflare/pages/public/_worker.js` de değiştiyse Pages projesi Cloudflare panelinden ayrıca geri
alınır. Bu işlemler kayıtları değiştirmez.
