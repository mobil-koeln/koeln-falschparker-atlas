# Copilot Instructions

Offenes Datenprodukt: Python zählt die Verwarnungen des Kölner Ordnungsamts (offene Bußgelddaten, ein CSV je Jahr seit
2015) nach Kategorie, Stadtteil, Straße und Uhrzeit, erzeugt SVG-Grafiken, README-Blöcke und die Daten einer
Leaflet-Karte in `site/`.

## Stack

Python 3.13, uv, pandas, shapely, requests, pytest. matplotlib nur für `docs/social.png`. Die Website ist statisches
HTML/JS mit Leaflet, ohne Build-Schritt.

## Aufbau

`quellen.py` (laden nach `.cache/`) → `einlesen.py` (beide Dateiformate der Stadt) → `tatbestaende.py` (Nummer → Text
→ Kategorie) und `adressen.py` (Tatort → Stadtteil) → `auswertung.py` (Tabellen in `data/`) → `charts.py`, `report.py`
(Grafiken, README, `site/data/`). `config.py` enthält die Kategorieregeln.

## Regeln

- Nie Einzeldaten veröffentlichen: kein Kennzeichen, Fabrikat, keine Hausnummer, keine Uhrzeit einer einzelnen
  Verwarnung. Nur Zählungen.
- Rohdaten bleiben in `.cache/` und kommen nie ins Repo.
- Verwarnungen zeigen Kontrollen, nicht das Falschparken selbst. Texte dürfen das nicht verwischen.
- Eine neue Kategorieregel braucht einen Test in `tests/test_tatbestaende.py`.
- `data/`, `docs/images/`, `site/data/` und die `generated:`-Blöcke der README sind erzeugt. Nie von Hand ändern.
- Texte, Docstrings und Kommentare auf Deutsch. Zahlen mit `charts.de()` und `charts.pct()` formatieren.

Tests: `make test`
