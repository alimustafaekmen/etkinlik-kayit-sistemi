#!/usr/bin/env bash
# Çalışan uygulamanın temel sayfalarını kontrol eder, veri değiştirmez.
# Kullanım: bash tests/smoke_test.sh <adres> [beklenen commit]
set -euo pipefail

URL="${1:-http://localhost:8000}"
COMMIT="${2:-}"
HATA=0

kontrol() {  # yol, beklenen HTTP kodu, yanıtta geçmesi gereken yazı
  local yanit kod
  yanit=$(curl -s --max-time 60 -w '\n%{http_code}' "$URL$1") || true
  kod="${yanit##*$'\n'}"
  if [ "$kod" = "$2" ] && grep -qF -- "$3" <<< "$yanit"; then
    echo "OK    $1 ($kod)"
  else
    echo "HATA  $1 ($kod, beklenen $2 ve '$3')"
    HATA=1
  fi
}

echo "Smoke test: $URL"
kontrol /health 200 '"status":"ok"'
[ -z "$COMMIT" ] || kontrol /health 200 "$COMMIT"
kontrol / 200 "Etkinlik"
kontrol /events/new 200 "csrf_token"
kontrol /static/style.css 200 ".btn"
kontrol /api/events 200 '"events"'
kontrol /api/events/999999 404 '"not_found"'
kontrol /metrics 200 '"events_total"'
exit $HATA
