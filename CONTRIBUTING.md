# Mitmachen

Danke für dein Interesse! Fehler, Ideen und Pull Requests sind willkommen.

## Einrichten

Voraussetzung ist [uv](https://docs.astral.sh/uv/).

```sh
make setup     # Abhängigkeiten installieren
make test      # Tests
make report    # Grafiken, README und Website-Daten aus den Tabellen in data/ erzeugen
make site      # Website lokal ansehen
```

Für `make build` brauchst du die Rohdaten: `make fetch` lädt sie (rund 550 MB) nach `.cache/`.

## Fehler und Ideen

* Schau zuerst, ob es schon ein [Issue](https://github.com/mobil-koeln/koeln-falschparker-atlas/issues) gibt.
* Falsche Zuordnung: Nenne Jahr, Straße und Tatbestandsnummer bzw. Kategorie und was du erwartet hast. Die Regeln für
  Kategorien stehen in `src/koeln_falschparker/config.py`, jede Nummer mit Ergebnis in
  [data/tatbestaende.csv](data/tatbestaende.csv).

## Pull Requests

1. Branch von `main` anlegen: `git checkout -b feat/mein-thema`
2. Tests ergänzen; `make test` muss durchlaufen.
3. Erzeugte Dateien (`data/`, `docs/images/`, `site/data/` und die Blöcke zwischen `<!-- generated:… -->` in der
   README) nur mit `make build report` neu erzeugen, nie von Hand ändern.
4. Ändert sich die Berechnung, passe [docs/methodik.md](docs/methodik.md) an, bei neuen Spalten
   [docs/daten.md](docs/daten.md).
5. Trage sichtbare Änderungen in [CHANGELOG.md](CHANGELOG.md) unter `[Unreleased]` ein.

## Commits

Wir nutzen [Conventional Commits](https://www.conventionalcommits.org): `feat:`, `fix:`, `docs:`, `chore:`.
`data:` ist für die Pipeline reserviert.
