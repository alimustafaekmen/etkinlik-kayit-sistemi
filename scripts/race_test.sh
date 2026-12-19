#!/usr/bin/env bash
# 4 kişilik etkinliğe aynı anda 40 kayıt isteği gönderir, tam 4'ü kabul edilmeli.
# Veri eklediği için canlıda çalıştırmayın. Kullanım: bash scripts/race_test.sh http://localhost:8788
set -euo pipefail
export API="$1/api/events"

ID=$(curl -fsS "$API" -H 'Content-Type: application/json' \
  -d '{"title":"Yarış testi","location":"CI","event_date":"2030-01-15T14:30","capacity":4}' \
  | sed -E 's/.*"id":([0-9]+).*/\1/')
export ID

kaydol() {
  curl -s -o /dev/null -w '%{http_code}\n' "$API/$ID/registrations" -H 'Content-Type: application/json' \
    -d "{\"full_name\":\"Test Kişi\",\"email\":\"kisi$1@ornek.com\"}"
}
export -f kaydol

KABUL=$(seq 1 40 | xargs -P 20 -I{} bash -c 'kaydol {}' | grep -c 201)
echo "4 kişilik etkinliğe aynı anda 40 istek: $KABUL kayıt kabul edildi"
[ "$KABUL" -eq 4 ]
