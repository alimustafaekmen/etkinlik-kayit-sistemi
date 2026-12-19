#!/usr/bin/env bash
# Final teslim dosyalarını submission/dist/final/ altına hazırlar: Project_Evidence.zip,
# kaynak kod ZIP'i (git archive), Project_Links.txt ve Final_Project_Report.pdf.
# Kullanım: bash scripts/package_submission.sh  (veya make package)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SUB="$ROOT/submission"
DIST="$SUB/dist/final"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$DIST"

# Kanıtlar + Kanban görüntüleri ve tasks.csv
cp -R "$SUB/Project_Evidence" "$STAGE/"
mkdir -p "$STAGE/Project_Evidence/01_Kanban"
cp "$ROOT"/kanban/screenshots/*.png "$ROOT"/kanban/screenshots/*.jpg "$STAGE/Project_Evidence/01_Kanban/" 2> /dev/null || true
cp "$ROOT/kanban/tasks.csv" "$STAGE/Project_Evidence/01_Kanban/"
find "$STAGE" \( -name .gitkeep -o -name .DS_Store \) -delete
rm -f "$DIST/Project_Evidence.zip"
(cd "$STAGE" && zip -q -r "$DIST/Project_Evidence.zip" Project_Evidence)

# Kaynak kod (sadece commit edilmiş dosyalar)
git -C "$ROOT" archive --format=zip --prefix=etkinlik-kayit-sistemi/ \
  -o "$DIST/etkinlik-kayit-sistemi-source.zip" HEAD
[ -z "$(git -C "$ROOT" status --porcelain)" ] || echo "UYARI: commit edilmemiş değişiklikler kaynak ZIP'ine girmedi" >&2

# Diğer teslim dosyaları
EKSIK=0
for f in Project_Links.txt Final_Project_Report.pdf; do
  if [ -f "$SUB/$f" ]; then cp "$SUB/$f" "$DIST/"; else echo "HATA: submission/$f yok" >&2; EKSIK=1; fi
done
[ "$EKSIK" -eq 0 ] || exit 1

echo "Teslim paketi hazır: submission/dist/final/"
ls -1 "$DIST"
