"""Konstanten, Kategorien und Pfade."""

from __future__ import annotations

import os
from pathlib import Path

USER_AGENT = "koeln-falschparker-atlas (open data research; https://github.com/mobil-koeln/koeln-falschparker-atlas)"

# Ein Datensatz je Jahr auf offenedaten-koeln.de. Neue Jahre findet `fetch` über dieses Muster.
DATASET_URL = "https://offenedaten-koeln.de/dataset/bussgelddaten-koeln-{year}"
FIRST_YEAR = 2015

# Bundeseinheitlicher Tatbestandskatalog des Kraftfahrt-Bundesamts: Die Seite verlinkt die aktuelle Textdatei.
BKAT_PAGE = "https://www.kba.de/DE/Themen/ZentraleRegister/FAER/BT_KAT_OWI/btkat_node.html"

# Alle Adressen Kölns mit Stadtteil und Koordinaten (Geoportal der Stadt Köln, Datenlizenz Deutschland Zero).
ADDRESS_URL = (
    "https://geoportal.stadt-koeln.de/arcgis/rest/services/basiskarten/adressen_gesamt/MapServer/0/query"
    "?where=1%3D1&outFields=strasse,hausnr,nr_stadtteil&returnGeometry=true&outSR=4326&geometryPrecision=5"
    "&orderByFields=objectid&f=json&resultRecordCount=20000&resultOffset={offset}"
)
GEO_URL = (
    "https://geoportal.stadt-koeln.de/arcgis/rest/services/Basiskarten/kgg/MapServer/3/query"
    "?where=objectid+is+not+null&outFields=nummer,name,nr_stadtbezirk,stadtbezirk"
    "&returnGeometry=true&outSR=4326&f=geojson"
)

# Kategorien in Prüfreihenfolge: Die erste Regel, deren Muster im Text des Tatbestands vorkommt, gewinnt.
# Die Muster wurden an allen Tatbeständen geprüft, die 99,5 % der Kölner Verwarnungen ausmachen
# (siehe tests/test_tatbestaende.py und data/tatbestaende.csv).
CATEGORIES: list[tuple[str, str]] = [
    ("E-Scooter", r"Elektrokleinstfahrzeug"),
    ("Geh- und Radweg", r"Geh- und Radweg|Gehweg eines getrennten Rad- und Gehwegs"),
    ("Radweg", r"Radweg|Radfahrstreifen|Schutzstreifen für den Radverkehr|Radverkehrsanlage|Fahrradstraße"),
    ("Gehweg", r"verbotswidrig auf dem Gehweg|Fußgängerbereich|Fußgängerzone"),
    ("Fußgängerüberweg", r"Fußgängerüberweg|Fußgängerfurt"),
    ("Feuerwehrzufahrt", r"Feuerwehr|Rettungsweg"),
    ("Schwerbehindertenparkplatz", r"Schwerbehindert"),
    ("Parkschein", r"Parkschein|Parkuhr|Parkscheibe"),
    ("Haltverbot", r"Haltverbot|Halteverbot"),
    ("Bewohnerparkplatz", r"Bewohner"),
    ("Verkehrsberuhigter Bereich", r"verkehrsberuhigten Bereich"),
    ("Kreuzung", r"Kreuzung|Einmündung"),
    ("Zweite Reihe", r"zweiten Reihe"),
    ("Ladeplatz", r"elektrisch betriebene"),
    ("Taxistand und Busspur", r"Taxen|Sonderfahrstreifen|Haltestellenschild"),
    ("Umweltzone", r"Luftverunreinigung"),
    ("Hauptuntersuchung", r"Hauptuntersuchung"),
]
SONSTIGES = "Sonstiges"
UNBEKANNT = "Code nicht im Katalog"

# Was Fußgängern und Radfahrern den Weg versperrt: der Schwerpunkt dieses Projekts.
FOKUS = ("Gehweg", "Radweg", "Geh- und Radweg")

ROT = "#E2001A"

WOCHENTAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober",
          "November", "Dezember"]


def root() -> Path:
    return Path(os.environ.get("FALSCHPARKER_ROOT", Path.cwd())).resolve()


def data_dir() -> Path:
    return root() / "data"


def cache_dir() -> Path:
    return root() / ".cache"


def images_dir() -> Path:
    return root() / "docs" / "images"
