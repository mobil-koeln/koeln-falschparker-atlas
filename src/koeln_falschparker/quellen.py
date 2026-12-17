"""Lädt die Quellen in den lokalen Cache (.cache/): Bußgelddaten je Jahr, Tatbestandskatalog, Adressen.

Die Rohdaten kommen nie ins Repo. Was geladen wurde, steht in data/quellen.csv (Adresse, Lizenz, Größe, Prüfsumme).
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urljoin

import requests

from .config import ADDRESS_URL, BKAT_PAGE, DATASET_URL, FIRST_YEAR, USER_AGENT, cache_dir, data_dir

LIZENZEN = {
    "dl-zero-de/2.0": "Datenlizenz Deutschland – Zero – Version 2.0",
    "dl-by-de/2.0": "Datenlizenz Deutschland – Namensnennung – Version 2.0",
}
QUELLEN_FIELDS = ["jahr", "datensatz", "datei", "lizenz", "aktualisiert", "bytes", "sha256"]

_session = requests.Session()
_session.headers["User-Agent"] = USER_AGENT


def _get(url: str, timeout=(15, 120), **kw) -> requests.Response:
    last = None
    for _ in range(3):
        try:
            r = _session.get(url, timeout=timeout, **kw)
            if r.status_code == 404:
                return r
            r.raise_for_status()
            return r
        except requests.RequestException as e:  # langsamer Server: bis zu drei Versuche
            last = e
    raise last


def parse_dataset_page(text: str) -> dict:
    """Datei, Lizenz und Aktualisierungsdatum aus der Seite eines Datensatzes."""
    files = re.findall(r'href="(https?://[^"]+\.csv)"', text)
    if not files:
        raise ValueError("keine CSV-Datei auf der Seite des Datensatzes")
    lic = re.search(r"dcat-ap\.de/def/licenses/([a-z0-9-]+/\d\.\d)", text)
    upd = re.search(r"Aktualisierung:\s*(\d{2})\.(\d{2})\.(\d{4})", re.sub(r"<[^>]+>", " ", text))
    return {
        "datei": html.unescape(files[0]),
        "lizenz": LIZENZEN.get(lic.group(1), lic.group(1)) if lic else "",
        "aktualisiert": f"{upd.group(3)}-{upd.group(2)}-{upd.group(1)}" if upd else "",
    }


def raw_path(year: int) -> Path:
    return cache_dir() / "raw" / f"{year}.csv"


def load_quellen() -> dict[int, dict]:
    p = data_dir() / "quellen.csv"
    if not p.exists():
        return {}
    with p.open(encoding="utf-8") as f:
        return {int(r["jahr"]): r for r in csv.DictReader(f)}


def save_quellen(rows: dict[int, dict]) -> None:
    p = data_dir() / "quellen.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, QUELLEN_FIELDS, lineterminator="\n")
        w.writeheader()
        for y in sorted(rows):
            w.writerow({k: rows[y].get(k, "") for k in QUELLEN_FIELDS})


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_years(last_year: int | None = None) -> list[tuple[int, str]]:
    """Lädt jedes Jahr, das neu ist oder sich geändert hat. Gibt (Jahr, Status) zurück."""
    known = load_quellen()
    last_year = last_year or date.today().year
    out = []
    for year in range(FIRST_YEAR, last_year + 1):
        page = DATASET_URL.format(year=year)
        r = _get(page, timeout=(15, 90))
        if r.status_code == 404:
            out.append((year, "noch nicht veröffentlicht"))
            continue
        meta = {"jahr": str(year), "datensatz": page, **parse_dataset_page(r.text)}
        old = known.get(year, {})
        path = raw_path(year)
        same = old.get("datei") == meta["datei"] and old.get("aktualisiert") == meta["aktualisiert"]
        if same and path.exists() and _sha256(path) == old.get("sha256"):
            out.append((year, "unverändert"))
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".part")
        with _get(meta["datei"], timeout=(15, 300), stream=True) as resp:
            with tmp.open("wb") as f:
                for chunk in resp.iter_content(1 << 20):
                    f.write(chunk)
        tmp.replace(path)
        meta["bytes"] = str(path.stat().st_size)
        meta["sha256"] = _sha256(path)
        status = "unverändert" if meta["sha256"] == old.get("sha256") else ("neu" if not old else "geändert")
        known[year] = meta
        out.append((year, status))
    save_quellen(known)
    return out


def bkat_path() -> Path:
    return cache_dir() / "bkat.txt"


def fetch_bkat() -> str:
    """Lädt die aktuelle Datenbank-Textdatei des Tatbestandskatalogs. Gibt ihre Adresse zurück."""
    r = _get(BKAT_PAGE)
    links = re.findall(r'href="([^"]*bet_datenbank_[^"]*_txt\.txt[^"]*)"', r.text)
    if not links:
        raise ValueError("Tatbestandskatalog: keine Datenbank-Datei auf der Seite des KBA gefunden")
    url = urljoin(BKAT_PAGE, html.unescape(links[0]))
    data = _get(url, timeout=(15, 300)).content
    bkat_path().parent.mkdir(parents=True, exist_ok=True)
    bkat_path().write_bytes(data)
    return url.split("?")[0]


def address_path() -> Path:
    return cache_dir() / "adressen.json"


def fetch_addresses() -> int:
    """Alle Adressen als Liste [Straße, Hausnummer, Stadtteil-Nr., Länge, Breite]."""
    rows, offset = [], 0
    while True:
        d = _get(ADDRESS_URL.format(offset=offset), timeout=(15, 180)).json()
        if "features" not in d:
            raise ValueError(f"Adressdienst: {d}")
        for f in d["features"]:
            a, g = f["attributes"], f.get("geometry") or {}
            rows.append([a["strasse"], a["hausnr"], str(a["nr_stadtteil"]), g.get("x"), g.get("y")])
        offset += len(d["features"])
        if not d.get("exceededTransferLimit") or not d["features"]:
            break
    if len(rows) < 100_000:
        raise ValueError(f"Adressdienst lieferte nur {len(rows)} Adressen")
    address_path().parent.mkdir(parents=True, exist_ok=True)
    address_path().write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return len(rows)
