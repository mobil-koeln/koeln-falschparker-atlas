"""Ordnet Tatorte (Straße und Hausnummer, wie das Ordnungsamt sie erfasst) einem Stadtteil zu.

Grundlage ist das Adressverzeichnis der Stadt: jede Adresse mit Stadtteil und Koordinaten. Die Schreibweisen
weichen ab (GROSS, Bindestriche, Bezirkskürzel wie „Kirchstr. RO“, 2022 kaputte Umlaute „Z?lpicher Str“),
deshalb wird über einen vereinfachten Schlüssel verglichen.
"""

from __future__ import annotations

import bisect
import re
from collections import defaultdict
from dataclasses import dataclass

_NUM = re.compile(r"\s*(\d+)\s*([a-zA-Z](?![a-zA-Z]))?")


def street_key(s: str) -> str:
    """'Neven-DuMont-Straße' und 'NEVEN-DU MONT-STR.' -> 'nevendumontstr'"""
    s = str(s).casefold().replace("straße", "str").replace("strasse", "str").replace("ß", "ss")
    return re.sub(r"[^0-9a-zäöü?]", "", s)


def wildcard_key(s: str) -> str:
    """Schlüssel, in dem jedes Nicht-ASCII-Zeichen ein ? ist: passt auf kaputte Umlaute der Daten von 2022."""
    s = str(s).casefold().replace("straße", "str").replace("strasse", "str")
    return re.sub(r"[^0-9a-z?]", "", re.sub(r"[^\x00-\x7f]", "?", s))


def house_number(s: str) -> tuple[int, str] | None:
    """'105-109' -> (105, ''), '99A' -> (99, 'a'). Ohne Ziffer am Anfang: None."""
    m = _NUM.match(str(s))
    if not m:
        return None
    return int(m.group(1)), (m.group(2) or "").casefold()


def tidy_name(s: str) -> str:
    """Name für Straßen, die nicht im Adressverzeichnis stehen: 'OVERSBURGSTR.' -> 'Oversburgstr.'"""
    s = re.sub(r"\s+", " ", str(s)).strip()
    if s.isupper():
        s = re.sub(r"[A-Za-zÄÖÜäöüß]+", lambda m: m.group(0).capitalize(), s.lower())
    return s


@dataclass(frozen=True)
class Ort:
    strasse: str
    stadtbezirk: str  # leer, wenn die Straße in mehreren Bezirken liegt und die Hausnummer nicht hilft
    stadtteil: str    # Nummer, leer wenn unklar
    im_verzeichnis: bool


class Geocoder:
    def __init__(self, addresses: list[list], stadtteile: dict[str, tuple[str, str]]):
        """addresses: [Straße, Hausnummer, Stadtteil-Nr., Länge, Breite];
        stadtteile: Nummer -> (Name, Stadtbezirk)."""
        self.stadtteile = stadtteile
        self.names: dict[str, str] = {}
        self.numbers: dict[str, list[tuple[int, str, str]]] = defaultdict(list)
        self.parts: dict[str, set[str]] = defaultdict(set)
        wild: dict[str, set[str]] = defaultdict(set)
        self.by_key: dict[str, list[tuple[float, float]]] = defaultdict(list)
        for name, nr, st, lon, lat in addresses:
            k = street_key(name)
            self.names.setdefault(k, name)
            self.parts[k].add(str(st))
            wild[wildcard_key(name)].add(k)
            hn = house_number(nr)
            if hn:
                self.numbers[k].append((hn[0], hn[1], str(st)))
            if lon is not None and lat is not None:
                self.by_key[k].append((float(lon), float(lat)))
        for v in self.numbers.values():
            v.sort()
        # Gleichnamige Straßen trägt das Verzeichnis mit Bezirkskürzel: „Hauptstr. Por“. Die Daten schreiben sie
        # „Hauptstr. (Porz)“ oder „HAUPTSTR. PO“. Angezeigt wird „Hauptstr. (Porz)“.
        bezirke = {b for _, b in stadtteile.values() if b}
        self.suffixed: dict[str, list[tuple[str, str]]] = defaultdict(list)
        for k, name in list(self.names.items()):
            m = re.match(r"^(.*\S)\s+([A-ZÄÖÜ][a-zäöü]{2})$", name)
            full = next((b for b in sorted(bezirke) if m and b.startswith(m.group(2))), None)
            if m and full:
                self.suffixed[street_key(m.group(1))].append((full.casefold(), k))
                self.names[k] = f"{m.group(1)} ({full})"
        self.key_of = {name: k for k, name in self.names.items()}
        self.wild = {w: next(iter(ks)) for w, ks in wild.items() if len(ks) == 1}
        self.prefixes = {}
        for nr, (name, bezirk) in stadtteile.items():
            for label in (name, bezirk):
                self.prefixes.setdefault(label.casefold(), set()).add(nr)
        self._cache: dict[tuple[str, str], Ort] = {}

    def bezirk(self, stadtteil: str) -> str:
        return self.stadtteile.get(stadtteil, ("", ""))[1]

    def _resolve_street(self, raw: str) -> tuple[str | None, set[str] | None]:
        k = street_key(raw)
        if k in self.names:
            return k, None
        if "?" in raw and wildcard_key(raw) in self.wild:
            return self.wild[wildcard_key(raw)], None
        m = re.match(r"^(.*?)\s*(?:\(([^)]+)\)|\s([A-Za-zÄÖÜäöü]{2,3}))\.?\s*$", raw)
        if m:
            base, token = street_key(m.group(1)), (m.group(2) or m.group(3)).casefold()
            variants = [k for suffix, k in self.suffixed.get(base, ())
                        if suffix.startswith(token) or any(self._matches(p, token) for p in self.parts[k])]
            if len(variants) == 1:
                return variants[0], None
            if base in self.names:
                allowed = set().union(*[v for lab, v in self.prefixes.items() if lab.startswith(token)] or [set()])
                return base, (allowed & self.parts[base]) or None
        return None, None

    def _matches(self, stadtteil: str, token: str) -> bool:
        return any(label.casefold().startswith(token) for label in self.stadtteile.get(stadtteil, ()))

    def lookup(self, strasse: str, hausnr: str) -> Ort:
        key = (strasse, hausnr)
        if key in self._cache:
            return self._cache[key]
        k, allowed = self._resolve_street(strasse)
        if k is None:
            ort = Ort(tidy_name(strasse), "", "", False)
        else:
            parts = allowed or self.parts[k]
            st = self._by_number(k, house_number(hausnr), parts)
            if not st and len(parts) == 1:
                st = next(iter(parts))
            bezirke = {self.bezirk(p) for p in parts}
            bezirk = self.bezirk(st) if st else (next(iter(bezirke)) if len(bezirke) == 1 else "")
            ort = Ort(self.names[k], bezirk, st, True)
        self._cache[key] = ort
        return ort

    def _by_number(self, k: str, hn: tuple[int, str] | None, parts: set[str]) -> str:
        """Genaue Hausnummer, sonst die nächste Nummer derselben Seite (gerade/ungerade) bis 20 Nummern weiter."""
        if not hn:
            return ""
        nums = [x for x in self.numbers.get(k, ()) if x[2] in parts]
        for n, letter, st in nums:
            if n == hn[0] and letter == hn[1]:
                return st
        same_side = [x for x in nums if x[0] % 2 == hn[0] % 2]
        if not same_side:
            return ""
        i = bisect.bisect_left(same_side, (hn[0], "", ""))
        near = [x for x in same_side[max(0, i - 1):i + 1] if abs(x[0] - hn[0]) <= 20]
        return min(near, key=lambda x: abs(x[0] - hn[0]))[2] if near else ""

    def centroid(self, strasse: str) -> tuple[float, float] | None:
        """Mittelpunkt aller Adressen einer Straße (Länge, Breite)."""
        pts = self.by_key.get(self.key_of.get(strasse, street_key(strasse)))
        if not pts:
            return None
        return (round(sum(p[0] for p in pts) / len(pts), 5), round(sum(p[1] for p in pts) / len(pts), 5))
