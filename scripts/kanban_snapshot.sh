#!/usr/bin/env bash
# Haftalık OnlineBeykoz teslim dosyalarını submission/dist/haftalik/Hafta_NN/ altına hazırlar:
#   Kanban_NN.Hafta.png               o haftanın pano görüntüsü
#   Kanban_10-NN.Hafta_Gecmisi.zip    10. haftadan o haftaya kadarki tüm pano görüntüleri
# Kullanım: bash scripts/kanban_snapshot.sh NN  (veya make kanban-snapshot WEEK=NN)
set -euo pipefail

WEEK="${1:-}"
case "$WEEK" in
  1[0-4]) ;;
  *) echo "Kullanım: bash scripts/kanban_snapshot.sh <hafta 10..14>" >&2; exit 2 ;;
esac

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SHOTS="$ROOT/kanban/screenshots"
OUT="$ROOT/submission/dist/haftalik/Hafta_$WEEK"
mkdir -p "$OUT"

# Haftanın görüntüsü (.png ya da .jpg)
shot() {
  for f in "$SHOTS/Kanban_$1.Hafta.png" "$SHOTS/Kanban_$1.Hafta.jpg"; do
    if [ -f "$f" ]; then echo "$f"; return; fi
  done
}

CURRENT="$(shot "$WEEK")"
[ -n "$CURRENT" ] || { echo "HATA: kanban/screenshots/Kanban_$WEEK.Hafta.png bulunamadı" >&2; exit 1; }
cp "$CURRENT" "$OUT/"

ZIP="$OUT/Kanban_10-$WEEK.Hafta_Gecmisi.zip"
rm -f "$ZIP"
for i in $(seq 10 "$WEEK"); do
  f="$(shot "$i")"
  if [ -n "$f" ]; then zip -q -j "$ZIP" "$f"; else echo "UYARI: Hafta $i görüntüsü yok" >&2; fi
done

echo "Hazır: submission/dist/haftalik/Hafta_$WEEK/"
ls -1 "$OUT" | sed 's/^/  /'
