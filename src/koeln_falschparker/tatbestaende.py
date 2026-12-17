"""Tatbestandsnummern -> Text des Bundeseinheitlichen Tatbestandskatalogs -> Kategorie.

Die Bußgelddaten der Stadt enthalten nur sechsstellige Nummern wie 112454. Ihr Text steht im Katalog des
Kraftfahrt-Bundesamts; die Kategorie ergibt sich aus Mustern im Text (config.CATEGORIES).
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

from .config import CATEGORIES, SONSTIGES, UNBEKANNT, data_dir

_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_RULES = [(name, re.compile(pat)) for name, pat in CATEGORIES]


def parse_bkat(path: Path) -> dict[str, str]:
    """Nummer -> Text der jüngsten Fassung. Felder sind durch ^ getrennt, der Text steht in Feld 1 bis 5."""
    best: dict[str, tuple[str, str]] = {}
    with path.open(encoding="utf-8-sig") as f:
        for line in f:
            p = line.rstrip("\r\n").split("^")
            if len(p) < 16 or not p[0].isdigit():
                continue
            dates = [x for x in p if _DATE.fullmatch(x)]
            until = dates[0] if dates else ""
            text = re.sub(r"\s+", " ", " ".join(x for x in p[1:6] if x)).strip()
            if p[0] not in best or until > best[p[0]][0]:
                best[p[0]] = (until, text)
    return {k: v[1] for k, v in best.items()}


def base_code(code: str) -> str:
    """142278.A -> 142278: Die Stadt hängt Varianten einen Buchstaben an."""
    return str(code).strip().split(".")[0]


def classify(text: str | None) -> str:
    if not text:
        return UNBEKANNT
    for name, rx in _RULES:
        if rx.search(text):
            return name
    return SONSTIGES


def table_path() -> Path:
    return data_dir() / "tatbestaende.csv"


def write_table(counts: dict[str, int], catalogue: dict[str, str]) -> dict[str, str]:
    """Schreibt data/tatbestaende.csv für alle vorkommenden Nummern; gibt Nummer -> Kategorie zurück."""
    rows = []
    for code, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
        text = catalogue.get(base_code(code))
        rows.append({"tatbestand": code, "kategorie": classify(text), "verwarnungen": n, "text": text or ""})
    p = table_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["tatbestand", "kategorie", "verwarnungen", "text"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return {r["tatbestand"]: r["kategorie"] for r in rows}
