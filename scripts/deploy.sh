#!/usr/bin/env bash
# Uygulamayı Cloudflare'e gönderir: önce Flask uygulaması (etkinlik-app), sonra pages.dev.
# Yeni commit yayına çıkınca smoke test çalıştırır.
# Kullanım: bash scripts/deploy.sh            -> https://etkinlik-kayit-sistemi.pages.dev
#           bash scripts/deploy.sh deneme     -> https://deneme.etkinlik-kayit-sistemi.pages.dev (ayrı veritabanı)
set -euo pipefail
cd "$(dirname "$0")/.."

BRANCH="${1:-main}"
SITE=https://etkinlik-kayit-sistemi.pages.dev
[ "$BRANCH" = main ] || SITE="https://$BRANCH.etkinlik-kayit-sistemi.pages.dev"
SHA="$(git rev-parse HEAD)"

npm ci --ignore-scripts --no-fund --no-audit
uv run --locked --group cloudflare pywrangler deploy --var "GIT_SHA:$SHA" --tag "${SHA:0:7}"

rm -rf cloudflare/public/static
cp -R src/etkinlik/static cloudflare/public/static
(cd cloudflare && ../node_modules/.bin/wrangler pages deploy --branch "$BRANCH" --commit-hash "$SHA" --commit-dirty=true)

for _ in $(seq 1 30); do
  if curl -fs "$SITE/health" | grep -qF "\"commit\":\"$SHA\""; then
    exec bash scripts/smoke_test.sh "$SITE"
  fi
  sleep 2
done
echo "HATA: $SITE/health yeni commit'i göstermiyor" >&2
exit 1
