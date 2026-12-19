.PHONY: help up down status logs setup run test lint format smoke check live deploy

SITE = https://etkinlik-kayit-sistemi.pages.dev

# 8000 doluysa sıradaki boş port seçilir. Elle seçmek için: make up PORT=8080
free_port = $(shell p=8000; while lsof -ti tcp:$$p -s tcp:listen >/dev/null 2>&1; do p=$$((p+1)); done; echo $$p)
docker_port = $(shell docker compose port web 8000 2>/dev/null | cut -d: -f2)

help:     ## Komutları listele
	@grep -E '^[a-z]+:.*##' Makefile | sed -E 's/^([a-z]+):[^#]*## /  make \1	/'

# Docker
up:       ## Uygulamayı Docker ile aç
	@export PORT=$(or $(PORT),$(docker_port),$(free_port)); \
	docker compose up --build --detach --wait && echo "Hazır: http://localhost:$$PORT"

down:     ## Docker'daki uygulamayı kapat (veriler kalır)
	@docker compose down

status:   ## Konteynerin durumunu göster
	@docker compose ps --format 'table {{.Name}}\t{{.Status}}\t{{.Ports}}'

logs:     ## Docker loglarını izle (Ctrl+C ile çık)
	@docker compose logs --follow

# Docker olmadan
setup:    ## .venv oluştur ve paketleri kur
	@echo "Sanal ortam hazırlanıyor (.venv)..."
	@if command -v uv >/dev/null; then \
		uv venv --quiet --clear --python 3.14 && uv pip install --quiet --python .venv -r requirements-dev.txt; \
	else \
		python3 -c 'import sys; sys.version_info >= (3, 12) or sys.exit("Python 3.12 veya daha yeni bir sürüm gerekiyor.")' && \
		python3 -m venv --clear .venv && .venv/bin/pip install --quiet --disable-pip-version-check -r requirements-dev.txt; \
	fi
	@echo "Paketler .venv klasörüne kuruldu."

# .venv yoksa veya paket listesi değiştiyse kurulum kendiliğinden çalışır
.venv/bin/pytest: requirements.txt requirements-dev.txt
	@$(MAKE) --no-print-directory setup

run: .venv/bin/pytest     ## Uygulamayı örnek verilerle aç (Ctrl+C ile kapat)
	@export PORT=$(or $(PORT),$(free_port)); echo "Adres: http://localhost:$$PORT"; \
	SEED_DEMO_DATA=true .venv/bin/flask --app src/etkinlik run --debug --port $$PORT

test: .venv/bin/pytest    ## Testleri çalıştır, kapsamı göster
	@.venv/bin/pytest -q --cov

lint: .venv/bin/pytest    ## Kod stilini kontrol et
	@.venv/bin/ruff check . && .venv/bin/ruff format --check .

format: .venv/bin/pytest  ## Kod stilini düzelt
	@.venv/bin/ruff check --fix . && .venv/bin/ruff format .

# Kontrol ve yayın
smoke:    ## Docker'daki uygulamanın sayfalarını kontrol et
	@bash tests/smoke_test.sh $(or $(APP_URL),http://localhost:$(or $(docker_port),8000))

check: lint test up smoke  ## Stil, test, Docker ve smoke testi sırayla çalıştır

live:     ## Canlı siteyi kontrol et
	@curl -fsS --max-time 15 $(SITE)/health && curl -fsS --max-time 15 $(SITE)/metrics && bash tests/smoke_test.sh $(SITE)

deploy:   ## Cloudflare'e yükle (hesap gerekir)
	@bash cloudflare/deploy.sh
