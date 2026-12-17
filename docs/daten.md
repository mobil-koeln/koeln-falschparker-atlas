# Daten

Alle Dateien in `data/` sind CSV in UTF-8 mit Kopfzeile. Sie werden von `make build` erzeugt; nie von Hand ändern.
Lizenz: Datenlizenz Deutschland – Namensnennung – Version 2.0, Quellenvermerk „Stadt Köln, Amt für öffentliche Ordnung;
Auswertung mobil.koeln“.

| Datei | Eine Zeile ist | Spalten |
| :--- | :--- | :--- |
| `jahre.csv` | Jahr × Kategorie | `jahr`, `kategorie`, `verwarnungen` |
| `monate.csv` | Monat × Kategorie | `jahr`, `monat`, `kategorie`, `verwarnungen` |
| `stadtteile.csv` | Jahr × Stadtteil × Kategorie | `jahr`, `stadtteil` (Nummer), `name`, `kategorie`, `verwarnungen` |
| `strassen.csv` | Jahr × Straße | `jahr`, `strasse`, `stadtbezirk`, `gesamt`, `gehweg`, `radweg`, `geh_und_radweg` |
| `strassen_orte.csv` | Straße | `strasse`, `lng`, `lat` (Mittelpunkt ihrer Adressen) |
| `zeiten.csv` | Jahr × Wochentag × Stunde | `jahr`, `wochentag` (0 = Montag), `stunde`, `gesamt`, `fokus` (Geh- und Radwege) |
| `tatbestaende.csv` | Tatbestandsnummer | `tatbestand`, `kategorie`, `verwarnungen` (alle Jahre), `text` (KBA-Katalog) |
| `abdeckung.csv` | Jahr | `jahr`, `verwarnungen`, `strasse_im_verzeichnis`, `mit_stadtteil`, `mit_zeit`, `code_im_katalog` |
| `quellen.csv` | Jahr | `jahr`, `datensatz`, `datei`, `lizenz`, `aktualisiert`, `bytes`, `sha256` der Rohdatei |
| `geo/stadtteile.geojson` | Stadtteil | Grenzen der 86 Stadtteile (Geoportal Köln) |

`stadtbezirk` in `strassen.csv` ist leer, wenn die Straße nicht im Adressverzeichnis steht. Verwarnungen ohne
Stadtteil fehlen in `stadtteile.csv`, zählen aber in allen anderen Tabellen.

## Website

`site/data/` enthält dieselben Zahlen kompakt für die Karte:

* `stadtteile.geojson`: Grenzen mit `w` = je Jahr `[gesamt, gehweg, radweg, geh_und_radweg]`
* `strassen.json`: `jahre`, `stand`, `summe` (stadtweit je Jahr, gleiche Reihenfolge) und `strassen` mit Name `n`,
  Bezirk `b`, Punkt `c` = `[lng, lat]` und `w` wie oben. Straßen mit weniger als 10 Verwarnungen in allen Jahren
  fehlen.
