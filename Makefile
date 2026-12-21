PYTHON ?= python3.12
BIN := .venv/bin
PORT ?= 8769
.PHONY: setup test check docs web build serve browser docker kafka airflow spark links
setup:
	$(PYTHON) -m venv .venv
	$(BIN)/python -m pip install -e '.[dev]'
	@if [ "$$(uname)" = Darwin ]; then $(BIN)/python -m scripts.mac_loader; fi
	$(BIN)/incident-lab list

test:
	$(BIN)/incident-lab test --all

check: test
	$(BIN)/ruff check .
	$(BIN)/ruff format --check .
	$(BIN)/python -m scripts.docs --check
	$(BIN)/python -m scripts.links

docs:
	$(BIN)/python -m scripts.docs

links:
	$(BIN)/python -m scripts.links --external

build:
	npm ci --ignore-scripts --no-audit --no-fund
	npm run build

web: build serve

serve:
	$(BIN)/python -m http.server $(PORT) --bind 127.0.0.1 --directory website

browser:
	npm test

docker:
	docker compose run --rm --build labs

kafka:
	docker compose run --rm kafka

airflow:
	docker compose run --rm airflow

spark:
	$(PYTHON) -m venv .venv-spark
	.venv-spark/bin/python -m pip install -r environments/spark/requirements.txt
	.venv-spark/bin/python environments/spark/skew.py
