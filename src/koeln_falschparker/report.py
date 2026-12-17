"""Erzeugt Grafiken, die generierten Blöcke der README und die Daten der Website aus data/*.csv."""

from __future__ import annotations

import hashlib
import json
import re
from urllib.parse import quote

import numpy as np
import pandas as pd

from . import charts, geo
from .charts import AVG, FAINT, ROT_DUNKEL, TEXT2, de, pct, signed_pct
from .config import FOKUS, MONATE, ROT, WOCHENTAGE, data_dir, images_dir, root

FOKUS_LABEL = "Geh- und Radwege"
SITE = "https://mobil-koeln.github.io/koeln-falschparker-atlas/"


def _read(name: str) -> pd.DataFrame:
    return pd.read_csv(data_dir() / name, keep_default_na=False)


def stand() -> str:
    q = _read("quellen.csv")
    d = pd.to_datetime(q["aktualisiert"].replace("", None)).max()
    return f"{d.day}. {MONATE[d.month - 1]} {d.year}" if pd.notna(d) else "unbekannt"


def replace_block(text: str, name: str, body: str) -> str:
    pat = re.compile(rf"(<!-- generated:{name} -->).*?(<!-- /generated:{name} -->)", re.S)
    if not pat.search(text):
        raise KeyError(f"Block {name} fehlt in README.md")
    return pat.sub(lambda m: m.group(1) + "\n" + body.strip("\n") + "\n" + m.group(2), text)


def badge(label: str, message: str, color: str = "E2001A") -> str:
    def esc(s: str) -> str:
        return quote(s.replace("-", "--").replace("_", "__"), safe="")

    return (f'<img src="https://img.shields.io/badge/{esc(label)}-{esc(message)}-{color}'
            f'?style=for-the-badge&labelColor=111111" alt="{label}: {message}">')


def table(rows: list[tuple], headers: list[str], align: str) -> str:
    sep = {"l": ":---", "r": "---:"}
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(sep[a] for a in align) + " |"]
    lines += ["| " + " | ".join(str(v).replace("|", "\\|") for v in row) + " |" for row in rows]
    return "\n".join(lines)


def change(new: float, old: float) -> float | None:
    return (new - old) / old if old else None


class Zahlen:
    """Alle Kennzahlen, die README, Grafiken und Website brauchen."""

    def __init__(self):
        j = _read("jahre.csv")
        self.by_cat = j.pivot_table(index="jahr", columns="kategorie", values="verwarnungen", aggfunc="sum",
                                    fill_value=0)
        self.years = list(self.by_cat.index)
        self.y, self.first = self.years[-1], self.years[0]
        self.prev = self.years[-2] if len(self.years) > 1 else self.y
        self.total = self.by_cat.sum(axis=1)
        self.fokus = self.by_cat.reindex(columns=list(FOKUS), fill_value=0)
        self.fokus_sum = self.fokus.sum(axis=1)
        s = _read("strassen.csv")
        s["fokus"] = s[["gehweg", "radweg", "geh_und_radweg"]].sum(axis=1)
        self.strassen = s
        t = _read("stadtteile.csv").astype({"stadtteil": str})
        self.teile = t
        self.zeiten = _read("zeiten.csv")
        self.abdeckung = _read("abdeckung.csv").set_index("jahr")

    def top_streets(self, year: int, n: int = 15) -> pd.DataFrame:
        s = self.strassen[(self.strassen["jahr"] == year) & (self.strassen["fokus"] > 0)]
        return s.sort_values(["fokus", "gesamt", "strasse"], ascending=[False, False, True]).head(n)

    def fokus_by_district(self, year: int) -> pd.Series:
        t = self.teile[(self.teile["jahr"] == year) & self.teile["kategorie"].isin(FOKUS)]
        s = t.groupby(["stadtteil", "name"])["verwarnungen"].sum().reset_index()
        s = s.sort_values(["verwarnungen", "name"], ascending=[False, True])  # gleiche Zahl: nach Name, stabil
        return s.set_index(["stadtteil", "name"])["verwarnungen"]


def build_charts(z: Zahlen, meta: str) -> None:
    img = images_dir()
    y, first, prev = z.y, z.first, z.prev
    top = z.top_streets(y, 15)
    big = ["Parkschein", "Haltverbot"]
    rest = z.total[y] - z.fokus_sum[y] - sum(z.by_cat.get(c, pd.Series(0, index=z.years))[y] for c in big)
    charts.overview(
        img / "auf-einen-blick.svg", "Falschparker · Köln", meta,
        [(de(z.total[y]), f"Verwarnungen {y}"),
         (de(z.fokus_sum[y]), f"auf {FOKUS_LABEL}n"),
         (signed_pct(change(z.fokus_sum[y], z.fokus_sum[prev])), f"{FOKUS_LABEL} ggü. {prev}"),
         (signed_pct(change(z.total[y], z.total[first])), f"alle Verwarnungen ggü. {first}")],
        [("Parkschein", z.by_cat["Parkschein"][y], AVG), ("Haltverbot", z.by_cat["Haltverbot"][y], TEXT2),
         ("Geh/Rad", z.fokus_sum[y], ROT), ("Übrige", rest, FAINT)],
        f"Meiste auf {FOKUS_LABEL}n: {top.iloc[0].strasse} ({de(top.iloc[0].fokus)})" if len(top) else "",
        f"{first}–{y} · {de(z.total.sum())} Verwarnungen")

    yrs = z.years
    other = z.total - z.fokus_sum - z.by_cat["Parkschein"] - z.by_cat["Haltverbot"]
    charts.years_chart(
        img / "verlauf.svg", "Verwarnungen je Jahr", meta,
        [{"name": "Alle Verwarnungen", "hero": de(z.total[y]), "hero_label": f"im Jahr {y}", "years": yrs,
          "series": [(FOKUS_LABEL, ROT, z.fokus_sum.tolist()), ("Parkschein", AVG, z.by_cat["Parkschein"].tolist()),
                     ("Haltverbot", TEXT2, z.by_cat["Haltverbot"].tolist()), ("Übrige", FAINT, other.tolist())]},
         {"name": f"Auf {FOKUS_LABEL}n", "hero": de(z.fokus_sum[y]), "hero_label": f"im Jahr {y}", "years": yrs,
          "series": [("Gehweg", ROT, z.fokus["Gehweg"].tolist()), ("Radweg", "#FF8A96", z.fokus["Radweg"].tolist()),
                     ("Geh- und Radweg", ROT_DUNKEL, z.fokus["Geh- und Radweg"].tolist())]}],
        "Zählt Verwarnungen, nicht Falschparker: Mehr Kontrollen ergeben mehr Verwarnungen.")

    d = z.fokus_by_district(y)
    charts.district_map(
        img / "karte.svg", f"{FOKUS_LABEL} je Stadtteil · {y}", meta,
        {nr: v for (nr, _), v in d.items()}, [(name, de(v)) for (_, name), v in d.items()],
        "wenige → viele Verwarnungen",
        f"{pct(z.abdeckung.loc[y, 'mit_stadtteil'] / z.abdeckung.loc[y, 'verwarnungen'])} der Verwarnungen "
        "einem Stadtteil zugeordnet")

    charts.ranking_bars(
        img / "strassen.svg", f"Straßen: {FOKUS_LABEL} · {y}", meta,
        [(r.strasse, r.stadtbezirk, r.fokus, de(r.fokus)) for r in top.itertuples()],
        "Verwarnungen wegen Parkens auf Gehweg, Radweg oder gemeinsamem Geh- und Radweg.",
        (de(top["fokus"].sum()), f"Verwarnungen in diesen {len(top)} Straßen, "
                                 f"{pct(top['fokus'].sum() / z.fokus_sum[y])} aller in {y}"))

    zt = z.zeiten[z.zeiten["jahr"] == y]
    grid = np.zeros((7, 24))
    for r in zt.itertuples():
        grid[r.wochentag, r.stunde] = r.fokus
    grid = grid / grid.sum() if grid.sum() else grid
    r, c = np.unravel_index(grid.argmax(), grid.shape)
    weekend = grid[5:].sum()
    charts.heatmap(
        img / "wann.svg", f"Wann verwarnt wird · {FOKUS_LABEL} · {y}", meta, grid,
        [w[:2] for w in WOCHENTAGE],
        "Zeigt, wann das Ordnungsamt kontrolliert, nicht wann am meisten falsch geparkt wird.",
        (f"{WOCHENTAGE[r]}, {c}–{c + 1} Uhr", f"die häufigste Stunde · Wochenende: {pct(weekend)} der Verwarnungen"))

    cats = z.by_cat.loc[y].sort_values(ascending=False)
    cats = cats[cats > 0]
    charts.ranking_bars(
        img / "arten.svg", f"Was verwarnt wird · {y}", meta,
        [(k, signed_pct(change(v, z.by_cat[k][first])) + f" ggü. {first}" if z.by_cat[k][first] else f"neu seit {first}",
          v, f"{de(v)} · {pct(v / z.total[y], 1 if v / z.total[y] < 0.1 else 0)}") for k, v in cats.items()],
        "Kategorie nach dem ersten Tatbestand der Verwarnung, Texte aus dem Tatbestandskatalog des KBA.")


def site_data(z: Zahlen) -> None:
    """site/data/: Stadtteile als GeoJSON und Straßen mit Mittelpunkt, je Jahr [gesamt, gehweg, radweg, geh+rad]."""
    out = root() / "site" / "data"
    out.mkdir(parents=True, exist_ok=True)
    cols = {"Gehweg": 1, "Radweg": 2, "Geh- und Radweg": 3}
    vals: dict[str, dict[int, list[int]]] = {}
    for r in z.teile.itertuples():
        v = vals.setdefault(r.stadtteil, {}).setdefault(r.jahr, [0, 0, 0, 0])
        v[0] += r.verwarnungen
        if r.kategorie in cols:
            v[cols[r.kategorie]] += r.verwarnungen
    src = json.loads(geo.geo_path().read_text(encoding="utf-8"))
    for f in src["features"]:
        p = f["properties"]
        p["w"] = [vals.get(p["nummer"], {}).get(y, [0, 0, 0, 0]) for y in z.years]
    (out / "stadtteile.geojson").write_text(json.dumps(src, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    orte = _read("strassen_orte.csv").set_index("strasse")
    s = z.strassen[z.strassen["strasse"].isin(orte.index)]
    streets = []
    for name, g in s.groupby("strasse"):
        if g["gesamt"].sum() < 10:  # sehr seltene Tatorte bleiben aus der Karte
            continue
        by_year = {r.jahr: [int(r.gesamt), int(r.gehweg), int(r.radweg), int(r.geh_und_radweg)] for r in g.itertuples()}
        o = orte.loc[name]
        streets.append({"n": name, "b": g["stadtbezirk"].iloc[-1], "c": [float(o.lng), float(o.lat)],
                        "w": [by_year.get(y, [0, 0, 0, 0]) for y in z.years]})
    meta = {"jahre": z.years, "stand": stand(),
            "summe": [[int(z.total[y])] + [int(z.fokus[k][y]) for k in FOKUS] for y in z.years],
            "strassen": streets}
    (out / "strassen.json").write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def bust_cache() -> None:
    """Hängt an app.js und style.css in site/index.html eine Prüfsumme an. GitHub Pages lässt Browser Dateien
    zehn Minuten zwischenspeichern; ohne neue Adresse liefe sonst neues HTML mit altem Skript."""
    site = root() / "site"
    index = site / "index.html"
    if not index.exists():
        return
    v = hashlib.sha256(b"".join((site / f).read_bytes() for f in ("app.js", "style.css"))).hexdigest()[:8]
    text = re.sub(r'(href="style\.css|src="app\.js)(\?v=\w+)?"', rf'\1?v={v}"', index.read_text(encoding="utf-8"))
    index.write_text(text, encoding="utf-8")


def readme_blocks(z: Zahlen) -> dict[str, str]:
    y, first, prev = z.y, z.first, z.prev
    blocks = {}
    blocks["badges"] = '<p align="center">\n' + "\n".join([
        badge("Stand", stand()), badge("Jahre", f"{first}–{y}", "30363D"),
        badge("Verwarnungen", de(z.total.sum()), "30363D")]) + "\n</p>"
    f_y, f_p, f_f = z.fokus_sum[y], z.fokus_sum[prev], z.fokus_sum[first]
    blocks["kurz"] = (
        f"Im Jahr **{y}** hat die Stadt Köln **{de(z.total[y])} Verwarnungen** erfasst, "
        f"**{de(f_y)}** davon wegen Parkens auf Gehwegen und Radwegen ({pct(f_y / z.total[y], 1)}). Das sind "
        f"{signed_pct(change(f_y, f_p))} gegenüber {prev} und {signed_pct(change(f_y, f_f))} gegenüber {first}.")
    blocks["jahre"] = table(
        [(yr, de(z.total[yr]), de(z.fokus_sum[yr]), pct(z.fokus_sum[yr] / z.total[yr], 1), de(z.fokus['Gehweg'][yr]),
          de(z.fokus['Radweg'][yr]), de(z.fokus['Geh- und Radweg'][yr])) for yr in reversed(z.years)],
        ["Jahr", "Verwarnungen", FOKUS_LABEL, "Anteil", "Gehweg", "Radweg", "Geh- und Radweg"], "lrrrrrr")
    top = z.top_streets(y, 30)
    prev_s = z.strassen[z.strassen["jahr"] == prev].set_index("strasse")["fokus"]
    blocks["strassen"] = table(
        [(i + 1, r.strasse, r.stadtbezirk or "–", de(r.fokus), de(r.gehweg), de(r.radweg), de(r.geh_und_radweg),
          de(prev_s.get(r.strasse, 0))) for i, r in enumerate(top.itertuples())],
        ["#", "Straße", "Stadtbezirk", FOKUS_LABEL, "Gehweg", "Radweg", "Geh- und Radweg", str(prev)], "llrrrrrr")
    d = z.fokus_by_district(y)
    dp = z.fokus_by_district(prev)
    dp = {nr: v for (nr, _), v in dp.items()}
    tot = z.teile[z.teile["jahr"] == y].groupby("stadtteil")["verwarnungen"].sum()
    blocks["stadtteile"] = table(
        [(i + 1, name, de(v), pct(v / tot.get(nr, 1), 1), de(dp.get(nr, 0))) for i, ((nr, name), v) in enumerate(d.items())],
        ["#", "Stadtteil", FOKUS_LABEL, "Anteil an allen Verwarnungen", str(prev)], "llrrr")
    cats = z.by_cat.loc[y].sort_values(ascending=False)
    blocks["arten"] = table(
        [(k, de(v), pct(v / z.total[y], 1), de(z.by_cat[k][first])) for k, v in cats.items() if v or z.by_cat[k][first]],
        ["Kategorie", str(y), "Anteil", str(first)], "lrrr")
    a = z.abdeckung
    blocks["abdeckung"] = table(
        [(yr, de(r.verwarnungen), pct(r.strasse_im_verzeichnis / r.verwarnungen, 1), pct(r.mit_stadtteil / r.verwarnungen, 1),
          pct(r.code_im_katalog / r.verwarnungen, 1)) for yr, r in a.sort_index(ascending=False).iterrows()],
        ["Jahr", "Verwarnungen", "Straße erkannt", "Stadtteil zugeordnet", "Tatbestand im Katalog"], "lrrrr")
    return blocks


def build() -> None:
    z = Zahlen()
    meta = f"Stand {stand()}"
    build_charts(z, meta)
    site_data(z)
    bust_cache()
    readme = root() / "README.md"
    text = readme.read_text(encoding="utf-8")
    for name, body in readme_blocks(z).items():
        text = replace_block(text, name, body)
    readme.write_text(text, encoding="utf-8")
