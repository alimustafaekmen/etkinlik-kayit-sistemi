#!/usr/bin/env bash
# Çalışan uygulamada temel adresleri kontrol eder. Veri değiştirmediği için canlıda da çalıştırılabilir.
# Kullanım: bash scripts/smoke_test.sh https://etkinlik-kayit-sistemi.pages.dev
set -euo pipefail

BASE_URL="${1:-${APP_URL:-http://localhost:8000}}"
BASE_URL="${BASE_URL%/}"
BODY_FILE="$(mktemp)"
trap 'rm -f "$BODY_FILE"' EXIT
FAILED=0

check() {
  local path="$1" expected_status="$2" expected_text="${3:-}"
  local status name="${path:0:40}"
  status=$(curl -s -o "$BODY_FILE" -w '%{http_code}' --max-time 60 "$BASE_URL$path") || true
  status="${status:-000}"
  if [[ "$status" != "$expected_status" ]]; then
    echo "HATA  $name -> HTTP $status (beklenen $expected_status)"
    FAILED=1
  elif [[ -n "$expected_text" ]] && ! grep -qF -- "$expected_text" "$BODY_FILE"; then
    echo "HATA  $name -> yanıtta '$expected_text' yok"
    FAILED=1
  else
    echo "OK    $name -> HTTP $status"
  fi
}

echo "Smoke test: $BASE_URL"
check "/health" 200 '"status":"ok"'
check "/" 200 "Etkinlik"
check "/api/events" 200 '"events"'
check "/metrics" 200 '"events_total"'
check "/events/new" 200 'csrf_token'
check "/static/style.css" 200
check "/api/events?q=$(printf 'a%.0s' {1..100})" 200 '"count":0'
check "/api/events/9007199254740991" 404 '"not_found"'

if [[ "$FAILED" -ne 0 ]]; then
  echo "Smoke test BAŞARISIZ"
  exit 1
fi
echo "Tüm smoke testleri başarılı"
