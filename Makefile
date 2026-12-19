.PHONY: help setup run test lint format up down logs smoke deploy

# 8000 doluysa sıradaki boş port seçilir. Elle seçmek için: make run PORT=8080
free_port = $(shell p=8000; while lsof -ti tcp:$$p -s tcp:listen >/dev/null; do p=$$((p+1)); done; echo $$p)
docker_port = $(shell docker compose port web 8000 2>/dev/null | cut -d: -f2)

help:     ## Komutları listele
	@grep -E '^[a-z]+: *##' Makefile | sed -E 's/^([a-z]+): *## /  make \1	/'

setup:    ## .venv oluştur ve paketleri kur
	@uv venv --quiet --clear --python 3.14
	@uv pip install --quiet --python .venv -r requirements-dev.txt
	@echo "Hazır. Uygulamayı açmak için: make run"

run:      ## Uygulamayı demo verisiyle aç
	@export PORT=$(or $(PORT),$(free_port)); echo "Adres: http://localhost:$$PORT"; \
	SEED_DEMO_DATA=true .venv/bin/flask --app src/etkinlik run --debug --port $$PORT

test:     ## Testleri ve kapsamı çalıştır
	@.venv/bin/pytest -q --cov

lint:     ## Kod stilini kontrol et
	@.venv/bin/ruff check . && .venv/bin/ruff format --check .

format:   ## Kod stilini düzelt
	@.venv/bin/ruff check --fix . && .venv/bin/ruff format .

up:       ## Docker ile başlat
	@export PORT=$(or $(PORT),$(docker_port),$(free_port)); \
	docker compose up --build --detach --wait && echo "Hazır: http://localhost:$$PORT"

down:     ## Docker'ı durdur (veriler kalır)
	@docker compose down

logs:     ## Docker loglarını izle
	@docker compose logs --follow

smoke:    ## Çalışan uygulamayı hızlıca kontrol et (APP_URL ile canlıyı da)
	@bash tests/smoke_test.sh $(or $(APP_URL),http://localhost:$(or $(docker_port),8000))

deploy:   ## Cloudflare'e gönder
	@bash cloudflare/deploy.sh
