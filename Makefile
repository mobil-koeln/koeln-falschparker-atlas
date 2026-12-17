# Falschparker-Atlas Köln – lokale Befehle. Alles läuft über uv.
.PHONY: help setup fetch build report update social site test clean

# Editable-Installationen werden unter macOS teils als "hidden" markiert und dann ignoriert;
# mit src im Pfad läuft das Paket unabhängig davon.
export PYTHONPATH := src
UV := uv run --frozen

help: ## Diese Hilfe
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-8s %s\n", $$1, $$2}'

setup: ## Abhängigkeiten installieren
	uv sync --frozen

fetch: ## Bußgelddaten, Tatbestandskatalog und Adressen nach .cache/ laden
	$(UV) falschparker fetch

build: ## Rohdaten zu den Tabellen in data/ zählen
	$(UV) falschparker build

report: ## Grafiken, README und Daten der Website erzeugen
	$(UV) falschparker report

update: fetch build report ## Alles nacheinander, wie die Pipeline

social: ## Social-Preview-Bild (docs/social.png) erzeugen
	$(UV) falschparker social

site: ## Website lokal ansehen: http://localhost:8000
	python3 -m http.server 8000 -d site

test: ## Tests
	$(UV) pytest -q

clean: ## Python-Caches löschen
	rm -rf .pytest_cache **/__pycache__
