"""Grafiken für die README als handgeschriebene SVG-Karten im dunklen Kartenstil.

Jede Grafik ist eine abgerundete dunkle Karte mit Kopfzeile, großen Kennzahlen und dem Diagramm bzw. der
Karte darunter. Der Stil ist derselbe wie in mobil-koeln/kvb-rad-analyse und kvb-aufzug-monitor.
"""

from __future__ import annotations

import math
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np
import pandas as pd
import shapely

from . import geo
from .config import ROT

# Kartenstil, abgestimmt auf die Karten in messeb/bvb-forecast; Akzent ist Rot statt Gelb.
CARD, BORDER, PANEL = "#161B22", "#30363D", "#2A3038"
TEXT, TEXT2, MUTED, FAINT = "#FFFFFF", "#C9D1D9", "#9AA4B2", "#6E7681"
AVG = "#AEB7C2"
ROT_DUNKEL = "#B3172B"
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
LAT0 = 50.94
KX = math.cos(math.radians(LAT0))  # Längengrade sind in Köln kürzer als Breitengrade

_BASE = np.array([0x2A, 0x30, 0x38])  # „keine“: dunkles Panel-Grau der Karten
LINE = "#4A525C"     # Grenzen der Stadtteile auf dunklem Grund
_RED = np.array([int(ROT[i:i + 2], 16) for i in (1, 3, 5)])


# --- Grundbausteine -------------------------------------------------------------------------------

def de(x: float | None, nd: int = 0) -> str:
    """Deutsche Zahlenschreibweise: 12.345,6"""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    s = f"{x:,.{nd}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def ramp(t: float) -> str:
    """Dunkelgrau (0, keine) bis Rot (1, die meisten)."""
    t = min(max(float(t), 0.0), 1.0)
    r, g, b = np.rint(_BASE + (_RED - _BASE) * t).astype(int)
    return f"#{r:02X}{g:02X}{b:02X}"


def _text(x, y, s, size, fill, weight="normal", anchor="start", spacing=0.0, extra="") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{spacing}"{extra}>{escape(str(s))}</text>')


def _open(w: int, h: int, label: str) -> list[str]:
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label, {chr(34): "&quot;"})}">',
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{CARD}" stroke="{BORDER}"/>']


def _header(out: list[str], w: int, title: str, meta: str) -> None:
    out.append(f'<rect x="24" y="21" width="4" height="17" rx="2" fill="{ROT}"/>')
    out.append(_text(36, 35, title.upper(), 13, TEXT, "700", spacing=1.4))
    if meta:
        out.append(_text(w - 24, 35, meta.upper(), 11.5, MUTED, "600", "end", 1.1))


def _hero(out: list[str], x: float, value: str, label: str, size: float = 32, anchor="start",
          color: str = TEXT, y: float = 84) -> None:
    out.append(_text(x, y, value, size, color, "800", anchor))
    out.append(_text(x, y + 20, label, 12, MUTED, anchor=anchor))


def _write(out: list[str], path: Path) -> None:
    out.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def _nice(v: float) -> float:
    if not v or v <= 0 or math.isnan(v):
        return 1.0
    e = 10 ** math.floor(math.log10(v))
    for m in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if m * e >= v * 0.999:
            return m * e
    return 10 * e


def _bar(x: float, y: float, w: float, h: float, fill: str, r: float = 2.5) -> str:
    """Balken mit abgerundeter Oberkante, unten bündig an der Grundlinie."""
    if h <= 0:
        return ""
    r = min(r, h, w / 2)
    return (f'<path d="M{x:.1f},{y + h:.1f}V{y + r:.1f}Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f}'
            f'H{x + w - r:.1f}Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f}V{y + h:.1f}Z" fill="{fill}"/>')


def _empty(out: list[str], cx: float, cy: float, msg: str) -> None:
    out.append(_text(cx, cy, msg, 13, FAINT, "600", "middle"))


# --- Projektion und Pfade für Karten --------------------------------------------------------------

class _Proj:
    """Lineare Projektion lng/lat -> Pixel, passend in ein Rechteck (x0, y0, w, h)."""

    def __init__(self, bounds, x0: float, y0: float, w: float, h: float):
        minx, miny, maxx, maxy = bounds
        self.s = min(w / ((maxx - minx) * KX), h / (maxy - miny))
        self.minx, self.maxy = minx, maxy
        self.ox = x0 + (w - (maxx - minx) * KX * self.s) / 2
        self.oy = y0 + (h - (maxy - miny) * self.s) / 2

    def xy(self, lng, lat):
        return (self.ox + (np.asarray(lng) - self.minx) * KX * self.s,
                self.oy + (self.maxy - np.asarray(lat)) * self.s)


def _ring(coords, proj: _Proj) -> str:
    a = np.asarray(coords)[:, :2]
    x, y = proj.xy(a[:, 0], a[:, 1])
    pts, last = [], None
    for p in zip(np.round(x, 1), np.round(y, 1)):
        if p != last:
            pts.append(f"{p[0]:g},{p[1]:g}")
            last = p
    return "M" + " ".join(pts) + "Z" if len(pts) > 2 else ""


def _path(geom, proj: _Proj, simplify: float = 0.00012) -> str:
    g = geom.simplify(simplify, preserve_topology=True)
    out = []
    for p in getattr(g, "geoms", [g]):
        out.append(_ring(p.exterior.coords, proj))
        out.extend(_ring(r.coords, proj) for r in p.interiors)
    return "".join(out)


def pct(x: float | None, nd: int = 0) -> str:
    return "–" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{de(x * 100, nd)} %"


def signed_pct(x: float | None) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    return ("+" if x > 0 else "−" if x < 0 else "±") + pct(abs(x))


def _cut(s: str, n: int) -> str:
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


# --- Auf einen Blick ------------------------------------------------------------------------------

W = 800


def overview(path: Path, title: str, meta: str, cols: list[tuple[str, str]], strip: list[tuple[str, float, str]],
             footer_left: str, footer_right: str) -> None:
    """Vier große Kennzahlen und ein Streifen mit den Anteilen der Kategorien."""
    h = 236
    out = _open(W, h, f"{title}: " + ", ".join(f"{lab} {val}" for val, lab in cols))
    _header(out, W, title, meta)
    cw = (W - 48) / len(cols)
    for i, (value, label) in enumerate(cols):
        x = 24 + i * cw
        _hero(out, x, value, label, 30, y=90)
        if i:
            out.append(f'<line x1="{x - 14:.1f}" x2="{x - 14:.1f}" y1="60" y2="114" stroke="{PANEL}"/>')
    bx, by, bwid, bh, gap = 24, 138, W - 48, 30, 3
    total = sum(s[1] for s in strip)
    out.append(f'<clipPath id="streifen"><rect x="{bx}" y="{by}" width="{bwid}" height="{bh}" rx="7"/></clipPath>')
    usable, x, labels = bwid - gap * (len(strip) - 1), bx, []
    out.append('<g clip-path="url(#streifen)">')
    for label, val, color in strip:
        w = usable * val / total if total else 0
        out.append(f'<rect x="{x:.1f}" y="{by}" width="{w:.1f}" height="{bh}" fill="{color}"/>')
        if w >= 7.2 * len(label):
            labels.append(_text(x + w / 2, by + 20, label, 12.5, CARD if color in (TEXT2, AVG) else TEXT, "700", "middle"))
        x += w + gap
    out.append("</g>")
    out.extend(labels)
    out.append(_text(24, h - 24, footer_left, 12, TEXT2))
    out.append(_text(W - 24, h - 24, footer_right, 12, MUTED, anchor="end"))
    _write(out, path)


# --- Verlauf über die Jahre -----------------------------------------------------------------------

def years_chart(path: Path, title: str, meta: str, panels: list[dict], note: str) -> None:
    """Je Panel: Name, Kennzahl, Jahre und gestapelte Werte [(Legende, Farbe, Werte)]."""
    ph, top = 170, 62
    h = top + len(panels) * (ph + 26) + 34
    out = _open(W, h, f"{title}: " + "; ".join(f"{p['name']} {p['hero']}" for p in panels))
    _header(out, W, title, meta)
    for i, p in enumerate(panels):
        y0 = top + i * (ph + 26)
        out.append(_text(24, y0 + 14, p["name"].upper(), 11.5, MUTED, "700", spacing=1.1))
        out.append(_text(24, y0 + 50, p["hero"], 26, TEXT, "800"))
        out.append(_text(24, y0 + 70, p["hero_label"], 12, MUTED))
        for j, (lab, col, _) in enumerate(p["series"]):
            ly = y0 + 100 + j * 18
            out.append(f'<rect x="24" y="{ly - 9}" width="10" height="10" rx="2" fill="{col}"/>')
            out.append(_text(40, ly, lab, 11.5, TEXT2))
        years = p["years"]
        sums = np.sum([s[2] for s in p["series"]], axis=0)
        vmax = _nice(max(sums) * 1.05)
        cx, cw, cy, ch = 270, W - 270 - 24, y0 + 30, ph - 50
        for f in (0, 0.5, 1):
            yy = cy + ch - ch * f
            out.append(f'<line x1="{cx}" x2="{cx + cw}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{PANEL}"/>')
            out.append(_text(cx - 8, yy + 4, de(vmax * f), 10.5, FAINT, anchor="end"))
        bw = cw / len(years)
        for k, yr in enumerate(years):
            x, base = cx + k * bw + bw * 0.18, cy + ch
            for _, col, vals in p["series"]:
                hh = ch * vals[k] / vmax
                out.append(_bar(x, base - hh, bw * 0.64, hh, col, 2 if base == cy + ch else 0))
                base -= hh
            out.append(_text(cx + k * bw + bw / 2, cy + ch + 16, str(yr), 10.5, FAINT, anchor="middle"))
    out.append(_text(24, h - 16, note, 11, FAINT))
    _write(out, path)


# --- Karte der Stadtteile -------------------------------------------------------------------------

def district_map(path: Path, title: str, meta: str, values: dict[str, float], ranking: list[tuple[str, str]],
                 legend: str, note: str) -> None:
    """Stadtteile eingefärbt nach Wert (Wurzelskala), rechts eine Rangliste."""
    h = 560
    props, geoms = geo.load()
    out = _open(W, h, f"{title}: " + ", ".join(f"{n} {v}" for n, v in ranking[:5]))
    _header(out, W, title, meta)
    proj = _Proj(geo.city_outline().bounds, 24, 60, 470, h - 120)
    vmax = max(values.values()) if values else 1
    for p, g in zip(props.itertuples(), geoms):
        v = values.get(p.nummer, 0)
        fill = ramp(math.sqrt(v / vmax)) if v else PANEL
        out.append(f'<path d="{_path(g, proj)}" fill="{fill}" stroke="{LINE}" stroke-width="0.6">'
                   f'<title>{escape(p.name)}: {de(v)}</title></path>')
    out.append(f'<path d="{_path(geo.city_outline(), proj)}" fill="none" stroke="{TEXT2}" stroke-width="1.2"/>')
    lx, ly = 520, 78
    out.append(_text(lx, ly, "STADTTEIL", 11, MUTED, "700", spacing=1.1))
    out.append(_text(W - 24, ly, "VERWARNUNGEN", 11, MUTED, "700", "end", 1.1))
    for i, (name, val) in enumerate(ranking[:20]):
        y = ly + 24 + i * 21
        out.append(f'<circle cx="{lx + 8}" cy="{y - 4}" r="8" fill="{ROT}"/>')
        out.append(_text(lx + 8, y, str(i + 1), 9.5, TEXT, "700", "middle"))
        out.append(_text(lx + 24, y, _cut(name, 22), 12, TEXT2))
        out.append(_text(W - 24, y, val, 12, TEXT, "700", "end"))
    gx, gy = 24, h - 44
    for k in range(6):
        out.append(f'<rect x="{gx + k * 26}" y="{gy}" width="26" height="10" fill="{ramp(k / 5)}"/>')
    out.append(_text(gx + 166, gy + 9, legend, 11, MUTED))
    out.append(_text(W - 24, h - 16, note, 11, FAINT, anchor="end"))
    _write(out, path)


# --- Rangliste als Balken -------------------------------------------------------------------------

def ranking_bars(path: Path, title: str, meta: str, rows: list[tuple[str, str, float, str]], note: str,
                 hero: tuple[str, str] | None = None) -> None:
    """rows: (Name, Zusatz, Wert, Text rechts)."""
    top = 120 if hero else 64
    h = top + len(rows) * 26 + 44
    out = _open(W, h, f"{title}: " + ", ".join(f"{r[0]} {r[3]}" for r in rows[:5]))
    _header(out, W, title, meta)
    if hero:
        _hero(out, 24, hero[0], hero[1], 26, y=86)
    vmax = max((r[2] for r in rows), default=1) or 1
    nx, bx, bw = 24, 300, W - 300 - 110
    for i, (name, extra, val, label) in enumerate(rows):
        y = top + i * 26
        out.append(_text(nx, y + 13, _cut(name, 30), 12.5, TEXT))
        if extra:
            out.append(_text(bx - 10, y + 13, extra, 11, MUTED, anchor="end"))
        w = max(bw * val / vmax, 2)
        out.append(f'<rect x="{bx}" y="{y + 2}" width="{w:.1f}" height="15" rx="3" fill="{ROT if i < 3 else ROT_DUNKEL}"/>')
        out.append(_text(bx + w + 8, y + 14, label, 12, TEXT, "700"))
    out.append(_text(24, h - 16, note, 11, FAINT))
    _write(out, path)


# --- Wochentag × Stunde ---------------------------------------------------------------------------

def heatmap(path: Path, title: str, meta: str, grid: np.ndarray, rows: list[str], note: str,
            hero: tuple[str, str]) -> None:
    """grid: 7 × 24 Anteile; Farbe von Dunkelgrau bis Rot."""
    h = 120 + 7 * 30 + 70
    out = _open(W, h, f"{title}: {hero[0]} {hero[1]}")
    _header(out, W, title, meta)
    _hero(out, 24, hero[0], hero[1], 26, y=86)
    gx, gy, cw, ch = 120, 124, (W - 120 - 24) / 24, 26
    vmax = grid.max() or 1
    for r in range(7):
        out.append(_text(gx - 10, gy + r * (ch + 4) + 17, rows[r], 12, TEXT2, anchor="end"))
        for c in range(24):
            v = grid[r, c]
            out.append(f'<rect x="{gx + c * cw + 1:.1f}" y="{gy + r * (ch + 4)}" width="{cw - 2:.1f}" height="{ch}" '
                       f'rx="3" fill="{ramp(math.sqrt(v / vmax)) if v else PANEL}"><title>{rows[r]} {c} Uhr: '
                       f'{pct(v, 1)}</title></rect>')
    for c in range(0, 24, 3):
        out.append(_text(gx + c * cw + cw / 2, gy + 7 * (ch + 4) + 14, f"{c} Uhr", 10.5, FAINT, anchor="middle"))
    out.append(_text(24, h - 16, note, 11, FAINT))
    _write(out, path)
