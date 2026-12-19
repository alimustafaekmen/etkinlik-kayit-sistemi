# Yayın (Cloudflare)

Site Cloudflare'in ücretsiz planında çalışıyor: https://etkinlik-kayit-sistemi.pages.dev

## Parçalar

| Parça | Nerede | Ne yapar |
|---|---|---|
| Pages projesi `etkinlik-kayit-sistemi` | [cloudflare/](../cloudflare) | pages.dev adresi. CSS ve görselleri verir, diğer istekleri uygulamaya iletir |
| Worker `etkinlik-app` | [src/worker.py](../src/worker.py), [wrangler.jsonc](../wrangler.jsonc) | Flask uygulamasını Durable Object içinde çalıştırır, veriler yanındaki SQLite'ta |

Durable Object, Cloudflare'in veriyi ve kodu aynı yerde tuttuğu tek kopya nesne. Yerelde `data/events.db` dosyası ne
işe yarıyorsa canlıda Durable Object'in SQLite'ı onu yapıyor: yeni sürüm yüklenince veya uygulama uykudan uyanınca
kayıtlar yerinde duruyor. Kod iki ortamda da aynı, sadece veritabanı bağlantısı farklı.

## İlk kurulum (bir kez)

Gerekenler: `brew install uv node` ve bir Cloudflare hesabı.

```bash
npm ci --ignore-scripts
npx wrangler login --use-keyring --scopes account:read user:read workers_scripts:write workers_tail:read pages:write

# SECRET_KEY sadece ilk deploy'da, geçici dosyadan verilir
F="$(mktemp)"; echo "SECRET_KEY=$(openssl rand -hex 32)" > "$F"
uv run --locked --group cloudflare pywrangler deploy --secrets-file "$F"; rm -f "$F"
```

Sürümler `package-lock.json`, `uv.lock` ve `pylock.toml` ile sabit. `--ignore-scripts` paketlerin kurulum sırasında
kod çalıştırmasını engelliyor.

## Yeni sürüm yayınlama

```bash
bash scripts/deploy.sh          # canlı
bash scripts/deploy.sh deneme   # deneme adresi, ayrı veritabanı
```

Betik önce uygulamayı, sonra pages.dev'i gönderir, `/health` yeni commit'i gösterince smoke test çalıştırır.

## Yerelde deneme

```bash
echo 'SECRET_KEY=yerel-deneme' > .dev.vars
npm ci --ignore-scripts && uv run --locked --group cloudflare pywrangler sync
cp -R src/etkinlik/static cloudflare/public/static
cd cloudflare && ../node_modules/.bin/wrangler pages dev -c wrangler.jsonc -c ../wrangler.jsonc --port 8788
```

Cloudflare hesabı gerekmez. CI da her pull request'te aynı ortamı açıp smoke testi ve `scripts/race_test.sh`'i
çalıştırır.

## İzleme

- `/health`: veritabanı durumu, sürüm ve yayındaki commit. Veritabanı okunamazsa 503.
- `/metrics`: etkinlik, kayıt ve dolu etkinlik sayısı.
- Loglar: Cloudflare paneli > Workers > `etkinlik-app` > Logs. JSON olduğu için `request_id` veya `capacity_full` ile
  aranabiliyor, ücretsiz planda 7 gün saklanıyor. Aynı yerdeki Metrics sekmesinde istek, hata ve CPU süresi var.
- Docker'da: `make logs`.

## Geri alma

Normal yol, hatalı PR'ı `git revert` ile geri alan yeni bir PR. Acil durumda `npx wrangler rollback --name etkinlik-app`
bir önceki sürüme döner. İkisi de kayıtları değiştirmez.
