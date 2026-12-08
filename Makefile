# Sık kullanılan komutlar. Liste için: make help
# Geliştirme .venv ile yapılıyor (uv, Python 3.12). Docker sadece üretim imajı için.
.DEFAULT_GOAL := help
.PHONY: help setup run test lint format up down logs docker-build smoke kanban-snapshot package clean check-venv

VENV := .venv
BIN := $(VENV)/bin
PORT ?= 8000
IMAGE ?= etkinlik-kayit-sistemi
# .venv eski bir Python ile (ör. sistemdeki 3.9) kurulduysa yakalamak için
PY312 := $(BIN)/python -c 'import sys; sys.exit(sys.version_info[:2] != (3, 12))' 2>/dev/null
export PORT

help:
	@awk 'BEGIN { FS = ":.*## " } /^# [^ ]+$$/ { printf "\n%s\n", substr($$0, 3) } /^[a-zA-Z_-]+:.*## / { printf "  make %-16s %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@echo

# Geliştirme
setup:              ## Ortamı kur (.venv + paketler)
	@command -v uv >/dev/null || { echo "uv bulunamadı. Kurulum: brew install uv"; exit 1; }
	@uv python install --quiet 3.12
	@if [ -d $(VENV) ]; then echo "> .venv zaten var, paketler güncelleniyor"; \
	else echo "> .venv oluşturuluyor"; uv venv --quiet --python 3.12 $(VENV); fi
	@$(PY312) || { echo ".venv Python 3.12 ile kurulmamış. Silip yeniden kurun: rm -rf .venv && make setup"; exit 1; }
	@uv pip install --quiet --python $(VENV) -r requirements-dev.txt
	@echo "> Hazır ($$($(BIN)/python --version)). Uygulamayı açmak için: make run"

check-venv:
	@test -x $(BIN)/python || { echo ".venv bulunamadı, önce: make setup"; exit 1; }
	@$(PY312) || { echo ".venv Python 3.12 değil. Silip yeniden kurun: rm -rf .venv && make setup"; exit 1; }

run: check-venv     ## Uygulamayı aç (demo verisiyle)
	@echo "> http://127.0.0.1:$(PORT) adresinde açılıyor (durdurmak için Ctrl+C)"
	@SEED_DEMO_DATA=true LOG_FORMAT=text $(BIN)/flask run --port $(PORT)

test: check-venv    ## Testleri çalıştır
	@$(BIN)/coverage run -m pytest -q --no-header
	@T=$$($(BIN)/coverage report --format=total); echo "> Kapsam: %$$T"; \
	[ $$T -ge 80 ] || { echo "Kapsam %80'in altında"; exit 1; }

lint: check-venv    ## Kod stilini kontrol et
	@$(BIN)/ruff check -q . && $(BIN)/ruff format -q --check . && echo "> Lint temiz"

format: check-venv  ## Kodu otomatik düzelt
	@$(BIN)/ruff format . && $(BIN)/ruff check --fix .

# Docker
up:                 ## Docker ile başlat
	@echo "> İmaj derleniyor ve başlatılıyor..."
	@docker compose --progress quiet up --build -d --wait || { docker compose --progress quiet stop; \
	echo "> Başlatılamadı, konteyner durduruldu. Sebep için: make logs, kaldırmak için: make down"; exit 1; }
	@echo "> Hazır: http://localhost:$(PORT)  (loglar: make logs, durdurmak: make down)"

down:               ## Docker'ı durdur
	@docker compose --progress quiet down
	@echo "> Durduruldu (veriler volume'da duruyor)"

logs:               ## Docker loglarını izle
	@docker compose logs -f

docker-build:       ## Sadece imajı derle
	docker build --build-arg GIT_SHA=$$(git rev-parse HEAD 2>/dev/null || echo local) -t $(IMAGE):latest .

smoke:              ## Çalışan uygulamayı hızlıca test et
	@bash scripts/smoke_test.sh $${APP_URL:-http://localhost:$(PORT)}

# Teslim
kanban-snapshot:    ## Haftalık Kanban dosyaları (WEEK=10)
	@test -n "$(WEEK)" || { echo "Hafta numarası gerekli: make kanban-snapshot WEEK=10"; exit 1; }
	@bash scripts/kanban_snapshot.sh $(WEEK)

package:            ## Final teslim paketi
	@bash scripts/package_submission.sh

clean:              ## Önbellekleri sil
	@rm -rf .pytest_cache .ruff_cache .coverage htmlcov
	@find . -name __pycache__ -type d -prune -not -path "./$(VENV)/*" -exec rm -rf {} +
	@echo "> Temizlendi"
