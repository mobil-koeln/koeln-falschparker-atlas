"""Liest eine Jahresdatei der Bußgelddaten in eine einheitliche Tabelle.

Die Stadt hat das Format zweimal geändert:
- 2015 bis 2021: datum_von (2015-01-12 12:59:00.000), strasse und hausnummer getrennt, UTF-8
- ab 2022: tatzeit (01.01.2022 12:40), tatort = Straße und Hausnummer in einem Feld, ab 2023 Latin-1

Kennzeichen, Fahrzeugart und Fabrikat werden gar nicht erst gelesen.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

_TATORT = re.compile(r"^(.*?)(?:\s+(\d+\s*[A-Za-z]?(?:\s*[-/+,]\s*\d*\s*[A-Za-z]?)*))?\s*$")


def _encoding(path: Path) -> str:
    with path.open("rb") as f:
        head = f.read(200_000)
    if head.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"
    try:
        head.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        return "latin-1"


def split_tatort(s: str) -> tuple[str, str]:
    """'Siegburger Str. 39/41' -> ('Siegburger Str.', '39/41'); ohne Hausnummer bleibt sie leer."""
    m = _TATORT.match(str(s))
    return (m.group(1).strip(), (m.group(2) or "").strip()) if m else (str(s).strip(), "")


def read_year(path: Path) -> pd.DataFrame:
    """Spalten: zeit (Datetime), strasse_roh, hausnr_roh, tatbestand."""
    enc = _encoding(path)
    head = pd.read_csv(path, sep=";", encoding=enc, nrows=0)
    names = {c: c.strip().lower() for c in head.columns}
    wanted = {"datum_von", "tatzeit", "strasse", "hausnummer", "tatort", "tatbestand1"}
    use = [c for c, n in names.items() if n in wanted]
    d = pd.read_csv(path, sep=";", encoding=enc, dtype=str, keep_default_na=False, usecols=use)
    d = d.rename(columns=names)
    if "tatort" in d:
        parts = d["tatort"].map(split_tatort)
        d["strasse_roh"] = parts.str[0]
        d["hausnr_roh"] = parts.str[1]
        zeit = pd.to_datetime(d["tatzeit"], format="%d.%m.%Y %H:%M", errors="coerce")
    else:
        d["strasse_roh"] = d["strasse"].str.strip()
        d["hausnr_roh"] = d["hausnummer"].str.strip()
        zeit = pd.to_datetime(d["datum_von"].str[:16], format="%Y-%m-%d %H:%M", errors="coerce")
    return pd.DataFrame({
        "zeit": zeit,
        "strasse_roh": d["strasse_roh"],
        "hausnr_roh": d["hausnr_roh"],
        "tatbestand": d["tatbestand1"].str.strip(),
    })
