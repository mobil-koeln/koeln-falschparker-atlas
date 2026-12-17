# Methodik

## Quelle

Die Stadt Köln veröffentlicht unter [Offene Daten Köln](https://offenedaten-koeln.de/) für jedes Jahr seit 2015 einen
Datensatz *Bußgelddaten Köln*. Jede Zeile ist eine Verwarnung des Amts für öffentliche Ordnung: Zeitpunkt, Tatort,
Kennzeichen-Kreis, Fahrzeugart, Fabrikat und bis zu drei Tatbestandsnummern. Fast alle betreffen den ruhenden Verkehr,
einige wenige Umweltzone und Hauptuntersuchung. Geschwindigkeitsmessungen sind nicht enthalten.

Das Format hat sich zweimal geändert:

| Jahre | Zeit | Ort | Kodierung |
| :--- | :--- | :--- | :--- |
| 2015–2021 | `datum_von` (`2015-01-12 12:59:00.000`) | `strasse` und `hausnummer` getrennt, meist in GROSSBUCHSTABEN | UTF-8 |
| 2022 | `tatzeit` (`01.01.2022 12:40`) | `tatort` mit Straße und Hausnummer | UTF-8, Umlaute teils als `?` |
| ab 2023 | `tatzeit` | `tatort` | Latin-1 |

## Zählen

* Eine Zeile ist eine Verwarnung. Sie zählt mit ihrem **ersten Tatbestand** (`tatbestand1`).
* Kennzeichen, Fahrzeugart und Fabrikat werden nicht gelesen.

## Kategorien

Die Tatbestandsnummer wird im [Bundeseinheitlichen Tatbestandskatalog](https://www.kba.de/DE/Themen/ZentraleRegister/FAER/BT_KAT_OWI/btkat_node.html)
des Kraftfahrt-Bundesamts nachgeschlagen, in der jüngsten Fassung. Nummern mit Buchstaben (`142278.A`) sind Varianten
der Stadt und zählen wie die Nummer ohne Buchstaben. Nummern ab 900000 vergibt die Stadt selbst; sie stehen nicht im
Katalog und zählen als *Code nicht im Katalog* (2025: 2,2 %).

Die Kategorie ergibt sich aus Mustern im Text, geprüft in fester Reihenfolge (`CATEGORIES` in
[`config.py`](../src/koeln_falschparker/config.py)). Die wichtigsten:

| Kategorie | Text enthält | Beispiel |
| :--- | :--- | :--- |
| E-Scooter | Elektrokleinstfahrzeug | 101133 |
| Geh- und Radweg | Geh- und Radweg | 141112, 141184 |
| Radweg | Radweg, Radfahrstreifen, Schutzstreifen für den Radverkehr | 141174, 142272, 112474 |
| Gehweg | verbotswidrig auf dem Gehweg, Fußgängerbereich, Fußgängerzone | 112454, 112402, 141106 |
| Parkschein | Parkschein, Parkuhr, Parkscheibe | 113140 |
| Haltverbot | Haltverbot | 141312, 141322 |

**Geh- und Radwege** fasst *Gehweg*, *Radweg* und *Geh- und Radweg* zusammen. Nicht dazu zählen Verstöße beim
erlaubten Gehwegparken mit Zeichen 315 (falsche Aufstellung, zu schweres Fahrzeug), das Parken vor einem
Fußgängerüberweg und abgestellte E-Scooter: Sie haben eigene Kategorien oder zählen als *Sonstiges*.

Jede Nummer, die in den Daten vorkommt, steht mit Text, Kategorie und Anzahl in
[`data/tatbestaende.csv`](../data/tatbestaende.csv).

## Stadtteil und Straße

Der Tatort wird mit dem [Adressverzeichnis](https://offenedaten-koeln.de/dataset/adressen-koeln) der Stadt abgeglichen
(rund 160.000 Adressen mit Stadtteil und Koordinaten):

1. Straßennamen werden vereinfacht verglichen: Groß- und Kleinschreibung, Leerzeichen, Bindestriche und „Straße/Str.“
   spielen keine Rolle. Kaputte Umlaute von 2022 (`Z?lpicher Str`) passen, wenn nur eine Straße in Frage kommt.
2. Gleichnamige Straßen führt das Verzeichnis mit Bezirkskürzel (`Hauptstr. Por`). Die Daten schreiben sie
   `Hauptstr. (Porz)` oder `HAUPTSTR. PO`; beides wird erkannt. Angezeigt wird `Hauptstr. (Porz)`.
3. Stadtteil: zuerst die genaue Hausnummer, sonst die nächste Nummer derselben Straßenseite bis 20 Nummern weiter.
   Liegt die Straße ganz in einem Stadtteil, reicht der Name.
4. Straßen zählen stadtweit nach Namen. Ihr Bezirk in den Tabellen ist der, in dem die meisten ihrer Verwarnungen
   liegen. Ihr Punkt auf der Karte ist der Mittelpunkt aller ihrer Adressen.

2025 wurden 93,6 % der Verwarnungen einem Stadtteil zugeordnet. Der Rest liegt vor allem auf Plätzen und Straßen ohne
Hausadressen (Turkuplatz, Oversburgstr.), am Flughafen oder hat einen Tatort ohne erkennbare Straße. Die Quote je Jahr
steht in [`data/abdeckung.csv`](../data/abdeckung.csv).

## Grenzen

* **Verwarnungen messen Kontrollen.** Wo das Ordnungsamt Schwerpunkte setzt, steigen die Zahlen, auch wenn dort nicht
  mehr falsch geparkt wird. Vergleiche zwischen Stadtteilen und Jahren sagen vor allem etwas über die Kontrollen.
* **Nur das Ordnungsamt.** Verwarnungen der Polizei und privater Parkraumbewirtschafter fehlen.
* **Erster Tatbestand.** Eine Verwarnung mit „Haltverbot“ und „Gehweg“ zählt nur einmal, nach dem ersten.
* **Katalogtext von heute.** Nummern werden mit der jüngsten Fassung des Katalogs gelesen. Die Bedeutung einer Nummer
  ändert sich selten; eine Änderung würde die Kategorie früherer Jahre verschieben.
* **Uhrzeit:** Die Heatmap zeigt, wann verwarnt wird. Nachts wird kaum kontrolliert, deshalb gibt es dann kaum
  Verwarnungen.
* **Keine Einwohnerzahlen.** Die Stadtteile werden nach absoluten Zahlen verglichen. Viele Verwarnungen in der
  Innenstadt entstehen bei Besuchern, nicht bei Anwohnern.
