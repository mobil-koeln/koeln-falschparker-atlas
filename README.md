# Falschparker-Atlas · Köln

<!-- generated:badges -->
<p align="center">
<img src="https://img.shields.io/badge/Stand-29.%20April%202026-E2001A?style=for-the-badge&labelColor=111111" alt="Stand: 29. April 2026">
<img src="https://img.shields.io/badge/Jahre-2015%E2%80%932025-30363D?style=for-the-badge&labelColor=111111" alt="Jahre: 2015–2025">
<img src="https://img.shields.io/badge/Verwarnungen-8.079.697-30363D?style=for-the-badge&labelColor=111111" alt="Verwarnungen: 8.079.697">
</p>
<!-- /generated:badges -->

Ein offenes Datenprodukt zu den **Verwarnungen wegen Falschparkens in Köln** seit 2015. Die Stadt veröffentlicht jedes
Jahr alle Verwarnungen des Ordnungsamts als CSV, nur mit Tatbestandsnummern und ohne Ortsbezug zum Stadtteil. Dieses
Projekt übersetzt die Nummern, ordnet die Tatorte den Stadtteilen zu und zeigt, **wo, wann und wie oft auf Gehwegen und
Radwegen verwarnt wird**.

<!-- generated:kurz -->
Im Jahr **2025** hat die Stadt Köln **794.222 Verwarnungen** erfasst, **84.597** davon wegen Parkens auf Gehwegen und Radwegen (10,7 %). Das sind +23 % gegenüber 2024 und +10 % gegenüber 2015.
<!-- /generated:kurz -->

* **Interaktive Karte:** [mobil-koeln.github.io/koeln-falschparker-atlas](https://mobil-koeln.github.io/koeln-falschparker-atlas/) mit Stadtteilen, Straßen und
  allen Jahren.
* **Wo:** Stadtteile und Straßen mit den meisten Verwarnungen auf Geh- und Radwegen.
* **Wann:** Wochentag und Uhrzeit der Verwarnungen.
* **Wie es sich entwickelt:** jedes Jahr seit 2015, nach Kategorie.
* **Offene Daten:** alle Zählungen als CSV in [`data/`](data).

> [!IMPORTANT]
> **Verwarnungen zeigen Kontrollen, nicht das Falschparken selbst.** Wo das Ordnungsamt oft kontrolliert, entstehen viele
> Verwarnungen. Eine Straße ohne Verwarnungen ist nicht unbedingt frei von Falschparkern.

<p align="center"><a href="https://to.messeb.com/contact"><img src="https://img.shields.io/badge/-messingfeld-0A66C2?style=flat-square&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZmlsbD0id2hpdGUiIGQ9Ik0yMC40NDcgMjAuNDUyaC0zLjU1NHYtNS41NjljMC0xLjMyOC0uMDI3LTMuMDM3LTEuODUyLTMuMDM3LTEuODUzIDAtMi4xMzYgMS40NDUtMi4xMzYgMi45Mzl2NS42NjdIOS4zNTFWOWgzLjQxNHYxLjU2MWguMDQ2Yy40NzctLjkgMS42MzctMS44NSAzLjM3LTEuODUgMy42MDEgMCA0LjI2NyAyLjM3IDQuMjY3IDUuNDU1djYuMjg2ek01LjMzNyA3LjQzM2EyLjA2MiAyLjA2MiAwIDEgMSAwLTQuMTI1IDIuMDYyIDIuMDYyIDAgMCAxIDAgNC4xMjV6TTcuMTE5IDIwLjQ1MkgzLjU1NVY5aDMuNTY0djExLjQ1MnpNMjIuMjI1IDBIMS43NzFDLjc5MiAwIDAgLjc3NCAwIDEuNzI5djIwLjU0MkMwIDIzLjIyNy43OTIgMjQgMS43NzEgMjRoMjAuNDUxQzIzLjIgMjQgMjQgMjMuMjI3IDI0IDIyLjI3MVYxLjcyOUMyNCAuNzc0IDIzLjIgMCAyMi4yMjIgMGguMDAzeiIvPjwvc3ZnPg==" alt="LinkedIn: messingfeld"></a></p>

## Auf einen Blick

<p align="center">
  <a href="https://mobil-koeln.github.io/koeln-falschparker-atlas/"><img src="docs/images/auf-einen-blick.svg" width="800"
       alt="Übersichtskarte: Verwarnungen im letzten Jahr, davon auf Geh- und Radwegen, Veränderung zum Vorjahr und seit 2015"></a>
</p>

<details>
<summary>Alle Jahre als Tabelle</summary>

<!-- generated:jahre -->
| Jahr | Verwarnungen | Geh- und Radwege | Anteil | Gehweg | Radweg | Geh- und Radweg |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025 | 794.222 | 84.597 | 10,7 % | 73.151 | 3.992 | 7.454 |
| 2024 | 603.768 | 68.575 | 11,4 % | 58.945 | 2.920 | 6.710 |
| 2023 | 501.032 | 51.058 | 10,2 % | 44.139 | 2.011 | 4.908 |
| 2022 | 600.289 | 59.268 | 9,9 % | 49.476 | 2.294 | 7.498 |
| 2021 | 589.089 | 67.547 | 11,5 % | 61.612 | 2.886 | 3.049 |
| 2020 | 678.398 | 77.713 | 11,5 % | 70.556 | 3.641 | 3.516 |
| 2019 | 754.306 | 82.758 | 11,0 % | 71.184 | 7.742 | 3.832 |
| 2018 | 839.562 | 80.030 | 9,5 % | 72.446 | 3.780 | 3.804 |
| 2017 | 827.812 | 70.397 | 8,5 % | 62.528 | 3.180 | 4.689 |
| 2016 | 921.353 | 75.179 | 8,2 % | 67.467 | 3.074 | 4.638 |
| 2015 | 969.866 | 77.218 | 8,0 % | 68.939 | 3.433 | 4.846 |
<!-- /generated:jahre -->

</details>

## Wo wird auf Geh- und Radwegen verwarnt?

<p align="center">
  <a href="https://mobil-koeln.github.io/koeln-falschparker-atlas/"><img src="docs/images/karte.svg" width="800"
       alt="Karte der Kölner Stadtteile, eingefärbt nach Verwarnungen wegen Parkens auf Geh- und Radwegen, mit Rangliste"></a>
</p>

<details>
<summary>Alle Stadtteile als Tabelle</summary>

<!-- generated:stadtteile -->
| # | Stadtteil | Geh- und Radwege | Anteil an allen Verwarnungen | 2024 |
| :--- | :--- | ---: | ---: | ---: |
| 1 | Ehrenfeld | 8.669 | 16,7 % | 5.933 |
| 2 | Altstadt/Nord | 6.738 | 10,2 % | 6.504 |
| 3 | Kalk | 4.318 | 9,0 % | 3.464 |
| 4 | Mülheim | 4.097 | 9,8 % | 3.321 |
| 5 | Ossendorf | 4.095 | 41,4 % | 4.014 |
| 6 | Neustadt/Nord | 4.005 | 7,8 % | 2.664 |
| 7 | Altstadt/Süd | 3.520 | 5,4 % | 3.505 |
| 8 | Neustadt/Süd | 2.977 | 6,1 % | 2.528 |
| 9 | Deutz | 2.667 | 5,2 % | 2.229 |
| 10 | Nippes | 2.604 | 6,8 % | 2.048 |
| 11 | Sülz | 2.542 | 9,8 % | 2.205 |
| 12 | Buchheim | 1.830 | 30,8 % | 951 |
| 13 | Neuehrenfeld | 1.494 | 13,5 % | 1.128 |
| 14 | Lindenthal | 1.400 | 4,0 % | 1.116 |
| 15 | Zollstock | 1.319 | 12,6 % | 908 |
| 16 | Bickendorf | 1.254 | 25,9 % | 816 |
| 17 | Niehl | 1.252 | 14,4 % | 1.153 |
| 18 | Riehl | 1.167 | 20,9 % | 1.043 |
| 19 | Porz | 1.147 | 11,7 % | 1.223 |
| 20 | Höhenberg | 1.086 | 18,1 % | 1.127 |
| 21 | Humboldt/Gremberg | 1.083 | 16,5 % | 990 |
| 22 | Bayenthal | 989 | 16,3 % | 812 |
| 23 | Bilderstöckchen | 978 | 15,9 % | 825 |
| 24 | Chorweiler | 813 | 6,6 % | 611 |
| 25 | Rodenkirchen | 809 | 8,9 % | 595 |
| 26 | Weidenpesch | 718 | 13,3 % | 423 |
| 27 | Poll | 702 | 17,9 % | 640 |
| 28 | Buchforst | 659 | 16,3 % | 396 |
| 29 | Klettenberg | 604 | 17,8 % | 722 |
| 30 | Holweide | 573 | 18,4 % | 293 |
| 31 | Ensen | 557 | 20,5 % | 145 |
| 32 | Brück | 514 | 19,8 % | 239 |
| 33 | Ostheim | 485 | 17,6 % | 437 |
| 34 | Vingst | 476 | 10,6 % | 488 |
| 35 | Junkersdorf | 415 | 18,7 % | 410 |
| 36 | Weiden | 390 | 5,5 % | 356 |
| 37 | Dellbrück | 372 | 7,0 % | 307 |
| 38 | Neubrück | 371 | 24,3 % | 256 |
| 39 | Longerich | 366 | 9,3 % | 308 |
| 40 | Braunsfeld | 360 | 4,8 % | 335 |
| 41 | Seeberg | 350 | 11,4 % | 294 |
| 42 | Pesch | 347 | 29,6 % | 223 |
| 43 | Müngersdorf | 306 | 13,7 % | 416 |
| 44 | Urbach | 269 | 11,8 % | 207 |
| 45 | Merkenich | 231 | 32,6 % | 164 |
| 46 | Widdersdorf | 230 | 26,4 % | 99 |
| 47 | Raderberg | 219 | 16,9 % | 87 |
| 48 | Mauenheim | 218 | 19,7 % | 158 |
| 49 | Wahn | 218 | 20,0 % | 165 |
| 50 | Raderthal | 213 | 25,9 % | 110 |
| 51 | Merheim | 201 | 8,4 % | 134 |
| 52 | Wahnheide | 195 | 18,7 % | 69 |
| 53 | Meschenich | 191 | 20,7 % | 58 |
| 54 | Blumenberg | 168 | 17,4 % | 163 |
| 55 | Rondorf | 166 | 16,3 % | 228 |
| 56 | Gremberghoven | 155 | 11,4 % | 71 |
| 57 | Worringen | 153 | 11,4 % | 144 |
| 58 | Eil | 139 | 11,6 % | 135 |
| 59 | Vogelsang | 134 | 25,3 % | 53 |
| 60 | Dünnwald | 124 | 8,4 % | 68 |
| 61 | Volkhoven/Weiler | 123 | 6,9 % | 81 |
| 62 | Rath/Heumar | 116 | 17,1 % | 154 |
| 63 | Zündorf | 110 | 9,2 % | 150 |
| 64 | Bocklemünd/Mengenich | 98 | 9,6 % | 42 |
| 65 | Höhenhaus | 96 | 6,5 % | 95 |
| 66 | Esch/Auweiler | 92 | 17,4 % | 80 |
| 67 | Marienburg | 90 | 8,3 % | 45 |
| 68 | Heimersdorf | 82 | 2,8 % | 57 |
| 69 | Godorf | 76 | 3,7 % | 52 |
| 70 | Stammheim | 73 | 11,6 % | 94 |
| 71 | Sürth | 72 | 9,4 % | 36 |
| 72 | Flittard | 63 | 17,6 % | 139 |
| 73 | Grengel | 56 | 2,7 % | 88 |
| 74 | Finkenberg | 51 | 6,5 % | 47 |
| 75 | Lövenich | 49 | 8,4 % | 48 |
| 76 | Elsdorf | 39 | 9,5 % | 3 |
| 77 | Westhoven | 39 | 6,7 % | 22 |
| 78 | Hahnwald | 37 | 16,2 % | 33 |
| 79 | Weiß | 34 | 22,5 % | 25 |
| 80 | Fühlingen | 32 | 7,6 % | 48 |
| 81 | Roggendorf/Thenhoven | 29 | 10,4 % | 32 |
| 82 | Lindweiler | 26 | 19,1 % | 38 |
| 83 | Immendorf | 25 | 6,8 % | 10 |
| 84 | Lind | 16 | 5,7 % | 21 |
| 85 | Langel | 2 | 14,3 % | 1 |
<!-- /generated:stadtteile -->

</details>

### Straßen

<p align="center">
  <img src="docs/images/strassen.svg" width="800"
       alt="Die Straßen mit den meisten Verwarnungen wegen Parkens auf Geh- und Radwegen im letzten Jahr">
</p>

<details>
<summary>Die 30 Straßen mit den meisten Verwarnungen</summary>

<!-- generated:strassen -->
| # | Straße | Stadtbezirk | Geh- und Radwege | Gehweg | Radweg | Geh- und Radweg | 2024 |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Vogelsanger Str. | Ehrenfeld | 3.743 | 3.678 | 65 | 0 | 2.669 |
| 2 | Butzweilerhofallee | Ehrenfeld | 2.835 | 1.759 | 1.076 | 0 | 3.131 |
| 3 | Kalker Hauptstr. | Kalk | 1.428 | 1.263 | 165 | 0 | 1.278 |
| 4 | Hohenzollernring | Innenstadt | 1.351 | 1.236 | 59 | 56 | 597 |
| 5 | Heliosstr. | Ehrenfeld | 858 | 858 | 0 | 0 | 557 |
| 6 | Berliner Str. | Mülheim | 767 | 760 | 5 | 2 | 589 |
| 7 | Amsterdamer Str. | Nippes | 767 | 454 | 12 | 301 | 437 |
| 8 | Magnusstr. | Innenstadt | 661 | 657 | 4 | 0 | 569 |
| 9 | Alteburger Str. | Rodenkirchen | 623 | 617 | 6 | 0 | 599 |
| 10 | Ehrenstr. | Innenstadt | 570 | 2 | 0 | 568 | 589 |
| 11 | Kautschukstr. | Nippes | 567 | 567 | 0 | 0 | 460 |
| 12 | Josefstr. | Porz | 531 | 155 | 0 | 376 | 347 |
| 13 | Sömmeringstr. | Ehrenfeld | 526 | 526 | 0 | 0 | 322 |
| 14 | Remscheider Str. | Kalk | 506 | 506 | 0 | 0 | 382 |
| 15 | Herbrandstr. | Ehrenfeld | 441 | 441 | 0 | 0 | 343 |
| 16 | Marienstr. | Ehrenfeld | 422 | 415 | 7 | 0 | 123 |
| 17 | Vitalisstr. | Ehrenfeld | 416 | 413 | 0 | 3 | 467 |
| 18 | Weißhausstr. | Lindenthal | 414 | 408 | 6 | 0 | 458 |
| 19 | Maybachstr. | Innenstadt | 408 | 352 | 56 | 0 | 257 |
| 20 | Fuchsstr. | Ehrenfeld | 406 | 406 | 0 | 0 | 169 |
| 21 | Friedrich-Karl-Str. | Nippes | 403 | 287 | 25 | 91 | 261 |
| 22 | Keplerstr. | Ehrenfeld | 386 | 385 | 1 | 0 | 411 |
| 23 | Leyendeckerstr. | Ehrenfeld | 385 | 385 | 0 | 0 | 224 |
| 24 | Gutenbergstr. | Ehrenfeld | 384 | 384 | 0 | 0 | 202 |
| 25 | Eisenmarkt | Innenstadt | 369 | 0 | 0 | 369 | 233 |
| 26 | Subbelrather Str. | Ehrenfeld | 367 | 321 | 41 | 5 | 337 |
| 27 | Rudi-Conin-Str. | Ehrenfeld | 366 | 366 | 0 | 0 | 400 |
| 28 | Am Walzwerk | Nippes | 366 | 366 | 0 | 0 | 314 |
| 29 | Venloer Str. | Ehrenfeld | 361 | 198 | 99 | 64 | 258 |
| 30 | Niehler Str. | Nippes | 340 | 294 | 8 | 38 | 259 |
<!-- /generated:strassen -->

</details>

Jede Straße und jedes Jahr gibt es auf der [Karte](https://mobil-koeln.github.io/koeln-falschparker-atlas/) und in [`data/strassen.csv`](data/strassen.csv).

## Wann wird verwarnt?

<p align="center">
  <img src="docs/images/wann.svg" width="800"
       alt="Verwarnungen wegen Parkens auf Geh- und Radwegen nach Wochentag und Uhrzeit">
</p>

## Verlauf

<p align="center">
  <img src="docs/images/verlauf.svg" width="800"
       alt="Verwarnungen je Jahr seit 2015: alle und nur auf Geh- und Radwegen">
</p>

## Was wird verwarnt?

<p align="center">
  <img src="docs/images/arten.svg" width="800" alt="Verwarnungen des letzten Jahres nach Kategorie">
</p>

<details>
<summary>Alle Kategorien als Tabelle</summary>

<!-- generated:arten -->
| Kategorie | 2025 | Anteil | 2015 |
| :--- | ---: | ---: | ---: |
| Parkschein | 277.847 | 35,0 % | 463.663 |
| Haltverbot | 223.150 | 28,1 % | 238.090 |
| Gehweg | 73.151 | 9,2 % | 68.939 |
| Sonstiges | 52.956 | 6,7 % | 37.192 |
| Verkehrsberuhigter Bereich | 32.554 | 4,1 % | 22.775 |
| Kreuzung | 22.484 | 2,8 % | 16.966 |
| Hauptuntersuchung | 21.386 | 2,7 % | 23.483 |
| Bewohnerparkplatz | 20.109 | 2,5 % | 5.601 |
| Code nicht im Katalog | 17.831 | 2,2 % | 39.371 |
| Umweltzone | 14.522 | 1,8 % | 18.355 |
| Geh- und Radweg | 7.454 | 0,9 % | 4.846 |
| Schwerbehindertenparkplatz | 6.973 | 0,9 % | 12.163 |
| Taxistand und Busspur | 5.070 | 0,6 % | 5.691 |
| Feuerwehrzufahrt | 4.778 | 0,6 % | 4.242 |
| Radweg | 3.992 | 0,5 % | 3.433 |
| Zweite Reihe | 3.593 | 0,5 % | 3.563 |
| E-Scooter | 2.785 | 0,4 % | 0 |
| Ladeplatz | 2.447 | 0,3 % | 0 |
| Fußgängerüberweg | 1.140 | 0,1 % | 1.493 |
<!-- /generated:arten -->

</details>

## So wird gerechnet

* **Eine Zeile ist eine Verwarnung.** Sie zählt mit ihrem ersten Tatbestand. Weitere Tatbestände derselben Verwarnung
  zählen nicht extra.
* **Kategorie:** Die Nummer wird im [Bundeseinheitlichen Tatbestandskatalog](https://www.kba.de/DE/Themen/ZentraleRegister/FAER/BT_KAT_OWI/btkat_node.html)
  des Kraftfahrt-Bundesamts nachgeschlagen. Muster im Text ordnen sie einer Kategorie zu, etwa „verbotswidrig auf dem
  Gehweg“. Jede Nummer mit Text und Kategorie steht in [`data/tatbestaende.csv`](data/tatbestaende.csv). Nummern ab 900000
  vergibt die Stadt selbst; sie stehen nicht im Katalog.
* **Geh- und Radwege** heißt: Parken oder Halten auf dem Gehweg, auf dem Radweg, Radfahrstreifen oder Schutzstreifen
  oder auf einem gemeinsamen Geh- und Radweg. Nicht dazu zählen Verstöße gegen erlaubtes Gehwegparken (Zeichen 315),
  etwa falsche Aufstellung.
* **Stadtteil:** Straße und Hausnummer werden mit dem Adressverzeichnis der Stadt abgeglichen. Fehlt die Hausnummer,
  hilft die nächste Nummer derselben Straßenseite. Liegt die Straße ganz in einem Stadtteil, reicht der Straßenname.
* **Straßen** zählen stadtweit nach Namen. Gleichnamige Straßen trägt das Adressverzeichnis mit Bezirk im Namen.
* **Keine Einzeldaten:** Kennzeichen, Fabrikat, Hausnummer und Uhrzeit einzelner Verwarnungen werden nicht
  veröffentlicht, nur Zählungen.

Mehr dazu in [docs/methodik.md](docs/methodik.md), die Datenablage steht in [docs/daten.md](docs/daten.md).

<details>
<summary>Wie viel zugeordnet werden konnte</summary>

<!-- generated:abdeckung -->
| Jahr | Verwarnungen | Straße erkannt | Stadtteil zugeordnet | Tatbestand im Katalog |
| :--- | ---: | ---: | ---: | ---: |
| 2025 | 794.222 | 98,6 % | 93,6 % | 97,8 % |
| 2024 | 603.768 | 98,4 % | 93,6 % | 97,6 % |
| 2023 | 501.032 | 98,2 % | 93,5 % | 97,6 % |
| 2022 | 600.289 | 96,4 % | 92,8 % | 98,2 % |
| 2021 | 589.089 | 98,4 % | 94,9 % | 96,1 % |
| 2020 | 678.398 | 98,2 % | 94,6 % | 95,9 % |
| 2019 | 754.306 | 98,1 % | 94,3 % | 95,5 % |
| 2018 | 839.562 | 94,7 % | 90,9 % | 95,3 % |
| 2017 | 827.812 | 98,0 % | 94,1 % | 95,6 % |
| 2016 | 921.353 | 97,1 % | 93,4 % | 95,9 % |
| 2015 | 969.866 | 96,5 % | 92,8 % | 95,9 % |
<!-- /generated:abdeckung -->

</details>

## Selbst ausführen

Voraussetzung ist [uv](https://docs.astral.sh/uv/). Die Rohdaten (rund 550 MB) landen in `.cache/` und nie im Repo.

```sh
make setup     # Abhängigkeiten installieren (uv sync)
make fetch     # Bußgelddaten, Tatbestandskatalog und Adressen laden
make build     # Rohdaten zu den Tabellen in data/ zählen
make report    # Grafiken, diese README und die Daten der Website erzeugen
make update    # alles nacheinander (wie die Pipeline)
make site      # Website lokal ansehen: http://localhost:8000
make test      # Tests
```

## Automatisierung

[`.github/workflows/update.yml`](.github/workflows/update.yml) läuft am 3. jedes Monats: Es prüft, ob die Stadt ein
neues Jahr veröffentlicht oder eine Datei geändert hat, zählt dann alles neu und committet Daten, Grafiken und README.
Über *Actions → Update Falschparker data → Run workflow* geht es auch von Hand.
[`.github/workflows/pages.yml`](.github/workflows/pages.yml) veröffentlicht den Ordner [`site/`](site) als Website.

## Mitmachen

Fehler gefunden oder eine Idee? Siehe [CONTRIBUTING.md](CONTRIBUTING.md). Hilfe steht in [SUPPORT.md](SUPPORT.md),
Änderungen im [CHANGELOG.md](CHANGELOG.md).

## Quellen und Lizenz

* **Verwarnungen:** [Bußgelddaten Köln](https://offenedaten-koeln.de/dataset/bussgelddaten-koeln-2025), Stadt Köln, Amt
  für öffentliche Ordnung, über [Offene Daten Köln](https://offenedaten-koeln.de/). Die Jahre 2016, 2019 und 2020
  stehen unter der *Datenlizenz Deutschland – Namensnennung – Version 2.0*, die übrigen unter *Datenlizenz Deutschland –
  Zero – Version 2.0*. Lizenz und Datei je Jahr stehen in [`data/quellen.csv`](data/quellen.csv).
* **Tatbestände:** Bundeseinheitlicher Tatbestandskatalog, Kraftfahrt-Bundesamt.
* **Adressen und Stadtteile:** [Geoportal der Stadt Köln](https://geoportal.stadt-koeln.de/), Datenlizenz Deutschland –
  Zero – Version 2.0.
* **Kartenhintergrund der Website:** © [OpenStreetMap](https://www.openstreetmap.org/copyright)-Mitwirkende;
  Luftbild: [Geobasis NRW](https://www.bezreg-koeln.nrw.de/geobasis-nrw), Datenlizenz Deutschland – Zero – Version 2.0.
* **Abgeleitete Daten in `data/`:** Datenlizenz Deutschland – Namensnennung – Version 2.0. Quellenvermerk:
  „Stadt Köln, Amt für öffentliche Ordnung; Auswertung mobil.koeln“.
* **Code:** MIT-Lizenz, siehe [LICENSE](LICENSE).

Dieses Projekt ist privat und steht in keiner Verbindung zur Stadt Köln.
