#!/usr/bin/env bash
# Uygulamayı Cloudflare'e gönderir. Kullanım: make deploy
# Yerelde denemek için: bash cloudflare/deploy.sh yerel
set -euo pipefail
cd "$(dirname "$0")"

SITE=https://etkinlik-kayit-sistemi.pages.dev
SHA=$(git rev-parse HEAD)
WRANGLER="npx --yes --ignore-scripts wrangler@4.176.0"

# 1. Paketler: Cloudflare Python'u WebAssembly ile çalıştırdığı için ona uygun sürümler indiriliyor
rm -rf python_modules
uv pip install --quiet --target python_modules --python cpython-3.14.2-emscripten-wasm32-musl \
  --only-binary :all: --extra-index-url https://index.pyodide.org/314.0.7 --index-strategy unsafe-best-match \
  -r ../requirements.txt workers-runtime-sdk==1.9.7

if [ "${1:-}" = yerel ]; then
  echo "SECRET_KEY=yerel-deneme" > .dev.vars
  cd pages
  exec $WRANGLER pages dev -c wrangler.jsonc -c ../wrangler.jsonc
fi

# 2. Flask uygulaması, 3. pages.dev adresi
$WRANGLER deploy --var "GIT_SHA:$SHA"
(cd pages && $WRANGLER pages deploy --branch main --commit-dirty=true)

# 4. Yeni sürüm yayına çıkınca kontrol
for _ in {1..60}; do
  curl -fs "$SITE/health" | grep -q "$SHA" && break
  sleep 2
done
bash ../tests/smoke_test.sh "$SITE" "$SHA"
