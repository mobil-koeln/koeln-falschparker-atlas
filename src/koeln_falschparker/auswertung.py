"""Rohdaten aller Jahre -> abgeleitete Tabellen in data/.

Ins Repo kommen nur Zählungen: je Jahr und Kategorie, Monat, Stadtteil, Straße, Wochentag und Stunde.
Einzelne Verwarnungen (Zeitpunkt, Hausnummer, Kennzeichen) werden nicht veröffentlicht.
"""

from __future__ import annotations

import json
from collections import Counter

import pandas as pd

from . import einlesen, geo, quellen, tatbestaende
from .adressen import Geocoder
from .config import FOKUS, data_dir

SPALTE = {"Gehweg": "gehweg", "Radweg": "radweg", "Geh- und Radweg": "geh_und_radweg"}


def _write(df: pd.DataFrame, name: str) -> None:
    p = data_dir() / name
    p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(p, index=False, lineterminator="\n")


def geocoder() -> Geocoder:
    props, _ = geo.load()
    stadtteile = {r.nummer: (r.name, r.stadtbezirk) for r in props.itertuples()}
    addresses = json.loads(quellen.address_path().read_text(encoding="utf-8"))
    return Geocoder(addresses, stadtteile)


def build(years: list[int] | None = None, log=print) -> dict[int, int]:
    catalogue = tatbestaende.parse_bkat(quellen.bkat_path())
    gc = geocoder()
    props, _ = geo.load()
    names = dict(zip(props["nummer"], props["name"]))
    years = years or sorted(quellen.load_quellen())
    kat_cache: dict[str, str] = {}
    code_counts: Counter = Counter()
    jahre, monate, teile, strassen, zeiten, abdeckung = [], [], [], [], [], []
    for year in years:
        path = quellen.raw_path(year)
        if not path.exists():
            raise FileNotFoundError(f"{path} fehlt: erst `falschparker fetch` ausführen")
        d = einlesen.read_year(path)
        code_counts.update(d["tatbestand"].value_counts().to_dict())
        for c in d["tatbestand"].unique():
            if c not in kat_cache:
                kat_cache[c] = tatbestaende.classify(catalogue.get(tatbestaende.base_code(c)))
        d["kategorie"] = d["tatbestand"].map(kat_cache)

        pairs = d[["strasse_roh", "hausnr_roh"]].drop_duplicates()
        orte = pd.DataFrame([gc.lookup(s, h).__dict__ for s, h in pairs.itertuples(index=False)], index=pairs.index)
        orte = pd.concat([pairs, orte], axis=1)
        d = d.merge(orte, on=["strasse_roh", "hausnr_roh"], how="left")

        d["jahr"] = year
        jahre.append(d.groupby(["jahr", "kategorie"]).size().rename("verwarnungen").reset_index())
        d["monat"] = d["zeit"].dt.month
        monate.append(d.dropna(subset=["monat"]).astype({"monat": int})
                      .groupby(["jahr", "monat", "kategorie"]).size().rename("verwarnungen").reset_index())
        t = d[d["stadtteil"] != ""].groupby(["jahr", "stadtteil", "kategorie"]).size().rename("verwarnungen").reset_index()
        t.insert(2, "name", t["stadtteil"].map(names))
        teile.append(t)

        s = d.assign(spalte=d["kategorie"].map(SPALTE).fillna("andere"))
        # Straßennamen sind im Adressverzeichnis stadtweit eindeutig (Dubletten tragen den Bezirk im Namen).
        wide = s.pivot_table(index=["jahr", "strasse"], columns="spalte", aggfunc="size", fill_value=0)
        wide = wide.reindex(columns=[*SPALTE.values(), "andere"], fill_value=0)
        wide.insert(0, "gesamt", wide.sum(axis=1))
        known = s[s["stadtbezirk"] != ""]
        main = known.groupby("strasse")["stadtbezirk"].agg(lambda x: x.value_counts().index[0])
        wide = wide.drop(columns="andere").reset_index()
        wide.insert(2, "stadtbezirk", wide["strasse"].map(main).fillna(""))
        strassen.append(wide)

        z = d.dropna(subset=["zeit"]).assign(wochentag=lambda x: x["zeit"].dt.day_of_week, stunde=lambda x: x["zeit"].dt.hour,
                                              fokus=lambda x: x["kategorie"].isin(FOKUS))
        zeiten.append(z.groupby(["jahr", "wochentag", "stunde"]).agg(gesamt=("fokus", "size"), fokus=("fokus", "sum"))
                      .reset_index())
        abdeckung.append({"jahr": year, "verwarnungen": len(d),
                          "strasse_im_verzeichnis": int(d["im_verzeichnis"].sum()),
                          "mit_stadtteil": int((d["stadtteil"] != "").sum()),
                          "mit_zeit": int(d["zeit"].notna().sum()),
                          "code_im_katalog": int((d["kategorie"] != tatbestaende.UNBEKANNT).sum())})
        log(f"{year}: {len(d):>9,} Verwarnungen, {abdeckung[-1]['mit_stadtteil'] / len(d):.1%} mit Stadtteil")

    _write(pd.concat(jahre), "jahre.csv")
    _write(pd.concat(monate), "monate.csv")
    _write(pd.concat(teile), "stadtteile.csv")
    st = pd.concat(strassen).sort_values(["jahr", "gesamt"], ascending=[True, False])
    _write(st, "strassen.csv")
    _write(pd.concat(zeiten), "zeiten.csv")
    _write(pd.DataFrame(abdeckung), "abdeckung.csv")
    orte = st[["strasse"]].drop_duplicates()
    cent = [gc.centroid(r.strasse) for r in orte.itertuples()]
    orte = orte.assign(lng=[c[0] if c else None for c in cent], lat=[c[1] if c else None for c in cent])
    _write(orte.dropna(subset=["lng"]).sort_values("strasse"), "strassen_orte.csv")
    tatbestaende.write_table(dict(code_counts), catalogue)
    return {a["jahr"]: a["verwarnungen"] for a in abdeckung}
