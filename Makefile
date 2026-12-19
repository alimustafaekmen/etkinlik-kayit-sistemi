# Sık kullanılan komutlar. Liste için: make help
.DEFAULT_GOAL := help
.PHONY: help setup run test lint format up down logs smoke kanban-snapshot package clean

# PORT verilmezse 8000'den başlayıp ilk boş port seçilir. Elle: make run PORT=8080
free_port = $(shell p=8000; while lsof -nP -iTCP:$$p -sTCP:LISTEN >/dev/null 2>&1; do p=$$((p+1)); done; echo $$p)
docker_port = $(shell docker compose port web 8000 2>/dev/null | cut -d: -f2)

help:
	@awk 'BEGIN { FS = ":.*## " } /^## / { printf "\n%s\n", substr($$0, 4) } /^[a-z-]+:.*## / { printf "  make %-16s %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@echo

## Geliştirme
setup:              ## Ortamı kur (.venv + paketler)
	@command -v uv >/dev/null || { echo "uv bulunamadı. Kurulum: brew install uv"; exit 1; }
	@uv sync --quiet --locked
	@echo "> Hazır ($$(uv run python --version)). Uygulamayı açmak için: make run"

run:                ## Uygulamayı aç (demo verisiyle)
	@PORT=$(or $(PORT),$(free_port)); \
	echo "> http://127.0.0.1:$$PORT adresinde açılıyor (durdurmak için Ctrl+C)"; \
	SEED_DEMO_DATA=true uv run flask run --port $$PORT

test:               ## Testleri çalıştır
	@uv run coverage run -m pytest -q --no-header
	@T=$$(uv run coverage report --format=total) && echo "> Kapsam: %$$T" || { echo "> Kapsam %$$T, sınırın altında"; exit 1; }

lint:               ## Kod stilini kontrol et
	@uv run ruff check -q . && uv run ruff format -q --check . && echo "> Lint temiz"

format:             ## Kodu otomatik düzelt
	@uv run ruff format . && uv run ruff check --fix .

## Docker
up:                 ## Docker ile başlat
	@echo "> İmaj derleniyor ve başlatılıyor..."
	@export PORT=$(or $(PORT),$(docker_port),$(free_port)); \
	docker compose --progress quiet up --build -d --wait || { docker compose --progress quiet stop; \
	echo "> Başlatılamadı, konteyner durduruldu. Sebep için: make logs, kaldırmak için: make down"; exit 1; }; \
	echo "> Hazır: http://localhost:$$PORT  (loglar: make logs, durdurmak: make down)"

down:               ## Docker'ı durdur
	@docker compose --progress quiet down
	@echo "> Durduruldu (veriler volume'da duruyor)"

logs:               ## Docker loglarını izle
	@docker compose logs -f

smoke:              ## Çalışan uygulamayı hızlıca test et (APP_URL ile canlıyı da)
	@bash scripts/smoke_test.sh $(or $(APP_URL),http://localhost:$(or $(PORT),$(docker_port),8000))

## Teslim
kanban-snapshot:    ## Haftalık Kanban dosyaları (WEEK=10)
	@bash scripts/kanban_snapshot.sh $(WEEK)

package:            ## Final teslim paketi
	@bash scripts/package_submission.sh

clean:              ## Önbellekleri sil
	@rm -rf .pytest_cache .ruff_cache .coverage htmlcov
	@find src tests -name __pycache__ -type d -prune -exec rm -rf {} +
	@echo "> Temizlendi"
