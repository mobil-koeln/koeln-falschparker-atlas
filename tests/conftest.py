"""Eine kleine Welt für Tests: zwei Jahre in beiden Formaten der Stadt, ein Katalogauszug und wenige Adressen."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]

# Zeilen im Format der KBA-Datenbank: Nummer^Text^…^gültig bis^gültig ab^…
BKAT = "\n".join(
    "^".join([code, text] + [""] * 10 + ["2099-12-31", "2014-05-01", "", "", "4"])
    for code, text in [
        ("112454", "Sie parkten verbotswidrig auf dem Gehweg."),
        ("141174", "Sie parkten auf einem <Radweg/Radfahrstreifen> (Zeichen 237)."),
        ("141112", "Sie parkten auf einem Geh- und Radweg (Zeichen <240/241>)."),
        ("113140", "Sie parkten im Bereich eines Parkscheinautomaten ohne gültigen Parkschein."),
        ("141312", "Sie parkten im absoluten Haltverbot (Zeichen 283)."),
        ("112484", "Sie parkten bei zulässigem Gehwegparken (Zeichen 315) nicht auf dem rechten Gehweg."),
    ]
)

ADRESSEN = [
    ["Venloer Str.", "10", "301", 6.93, 50.94],
    ["Venloer Str.", "12", "301", 6.931, 50.941],
    ["Venloer Str.", "300", "401", 6.91, 50.95],
    ["Zülpicher Str.", "5", "101", 6.94, 50.93],
    ["Kirchstr.", "1", "101", 6.95, 50.93],
    ["Kirchstr. Rod", "1", "201", 6.99, 50.89],
    ["Kirchstr. Por", "1", "701", 7.06, 50.88],
]

# 2015 bis 2021: getrennte Spalten, UTF-8 mit BOM
OLD = """﻿Jahr ;Monat ;datum_von;kennzeichen1;fahrzeugart;fabrikat;strasse;hausnummer;tatbestand1;tatbestand2;tatbestand3
2021;3;2021-03-01 08:15:00.000;K;PKW;FORD;VENLOER STR.;10;112454;;
2021;3;2021-03-01 09:15:00.000;K;PKW;FORD;VENLOER STR.;300;141174;;
2021;3;2021-03-02 10:15:00.000;K;PKW;FORD;Z?LPICHER STR;5;113140;;
2021;4;2021-04-03 11:15:00.000;K;PKW;FORD;KIRCHSTR. RO;;141312;;
2021;4;2021-04-04 12:15:00.000;K;PKW;FORD;UNBEKANNTER WEG;3;999999;;
"""
# ab 2022: Straße und Hausnummer in tatort, ab 2023 Latin-1
NEW = """jahr;monat;tatzeit;kennzeichen1;fahrzeugart;fabrikat;tatort;tatbestand1;tatbestand2;tatbestand3
2023;5;02.05.2023 07:05;K;PKW;Opel;Venloer Str. 12;112454;;
2023;5;02.05.2023 07:10;K;PKW;Opel;Venloer Str. 12-14;141112;;
2023;5;03.05.2023 18:00;K;PKW;Opel;Venloer Str.  ;112484;;
2023;6;04.06.2023 09:00;K;PKW;Opel;Zülpicher Str. 5;112454;;
"""


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setenv("FALSCHPARKER_ROOT", str(tmp_path))
    (tmp_path / "data" / "geo").mkdir(parents=True)
    shutil.copy(REPO / "data" / "geo" / "stadtteile.geojson", tmp_path / "data" / "geo")
    cache = tmp_path / ".cache"
    (cache / "raw").mkdir(parents=True)
    (cache / "bkat.txt").write_text("﻿" + BKAT + "\n", encoding="utf-8")
    (cache / "adressen.json").write_text(json.dumps(ADRESSEN, ensure_ascii=False), encoding="utf-8")
    (cache / "raw" / "2021.csv").write_text(OLD, encoding="utf-8")
    (cache / "raw" / "2023.csv").write_bytes(NEW.replace("\n", "\r\n").encode("latin-1"))
    (tmp_path / "data" / "quellen.csv").write_text(
        "jahr,datensatz,datei,lizenz,aktualisiert,bytes,sha256\n"
        "2021,x,x,Datenlizenz Deutschland – Zero – Version 2.0,2022-04-01,1,a\n"
        "2023,x,x,Datenlizenz Deutschland – Zero – Version 2.0,2024-04-29,1,b\n", encoding="utf-8")
    shutil.copy(REPO / "README.md", tmp_path / "README.md")
    from koeln_falschparker import geo

    geo.load.cache_clear()
    geo.city_outline.cache_clear()
    return tmp_path
