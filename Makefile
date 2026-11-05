.PHONY: install test run docker-build docker-up clean help

help:
	@echo "AutoCut AI — CapCut-Grade Video Editor Makefile Targets:"
	@echo "  make install       Install python virtualenv & dependencies"
	@echo "  make test          Execute pytest test suite"
	@echo "  make run           Run local FastAPI Web Studio on port 8000"
	@echo "  make docker-build  Build production Docker container"
	@echo "  make docker-up     Start Docker compose environment"
	@echo "  make clean         Purge temp and storage artifacts"

install:
	python3 -m venv .venv
	./.venv/bin/pip install --upgrade pip
	./.venv/bin/pip install -r requirements.txt

test:
	PYTHONPATH=. ./.venv/bin/pytest tests/ -v

run:
	PYTHONPATH=. ./.venv/bin/uvicorn autocut.api.app:app --host 0.0.0.0 --port 8000 --reload

docker-build:
	docker build -t autocut-ai:latest .

docker-up:
	docker compose up -d

clean:
	rm -rf storage/temp/* storage/uploads/* storage/exports/* .pytest_cache __pycache__

