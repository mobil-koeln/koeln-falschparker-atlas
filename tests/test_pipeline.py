import csv
import json

import pandas as pd

from koeln_falschparker import auswertung, report


def rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_build_counts_both_formats(world):
    totals = auswertung.build(log=lambda *_: None)
    assert totals == {2021: 5, 2023: 4}
    j = pd.read_csv(world / "data" / "jahre.csv")
    got = {(r.jahr, r.kategorie): r.verwarnungen for r in j.itertuples()}
    assert got[(2021, "Gehweg")] == 1 and got[(2021, "Radweg")] == 1 and got[(2021, "Parkschein")] == 1
    assert got[(2021, "Code nicht im Katalog")] == 1
    assert got[(2023, "Gehweg")] == 2 and got[(2023, "Geh- und Radweg")] == 1 and got[(2023, "Sonstiges")] == 1

    s = pd.read_csv(world / "data" / "strassen.csv", keep_default_na=False)
    v = s[(s.jahr == 2023) & (s.strasse == "Venloer Str.")].iloc[0]
    assert (v.gesamt, v.gehweg, v.geh_und_radweg, v.stadtbezirk) == (3, 1, 1, "Lindenthal")
    t = pd.read_csv(world / "data" / "stadtteile.csv", dtype={"stadtteil": str})
    assert set(t[t.jahr == 2021].stadtteil) == {"301", "401", "101", "201"}
    zeiten = pd.read_csv(world / "data" / "zeiten.csv")
    assert zeiten[(zeiten.jahr == 2023) & (zeiten.stunde == 7)].fokus.sum() == 2
    tb = {r["tatbestand"]: r["kategorie"] for r in rows(world / "data" / "tatbestaende.csv")}
    assert tb["112484"] == "Sonstiges" and tb["999999"] == "Code nicht im Katalog"


def test_no_personal_data_in_outputs(world):
    auswertung.build(log=lambda *_: None)
    report.build()
    text = "".join(p.read_text(encoding="utf-8") for p in (world / "data").glob("*.csv"))
    for needle in ("Opel", "FORD", "PKW", "kennzeichen", "07:05"):
        assert needle not in text


def test_report_writes_readme_charts_and_site(world):
    auswertung.build(log=lambda *_: None)
    report.build()
    readme = (world / "README.md").read_text(encoding="utf-8")
    assert "Im Jahr **2023**" in readme and "| Venloer Str. |" in readme
    for name in ("auf-einen-blick", "karte", "strassen", "wann", "verlauf", "arten"):
        assert (world / "docs" / "images" / f"{name}.svg").read_text(encoding="utf-8").startswith("<svg")
    meta = json.loads((world / "site" / "data" / "strassen.json").read_text(encoding="utf-8"))
    assert meta["jahre"] == [2021, 2023]
    geo = json.loads((world / "site" / "data" / "stadtteile.geojson").read_text(encoding="utf-8"))
    assert all(len(f["properties"]["w"]) == 2 for f in geo["features"])


def test_replace_block_requires_marker():
    assert report.replace_block("a<!-- generated:x -->old<!-- /generated:x -->b", "x", "neu") == \
        "a<!-- generated:x -->\nneu\n<!-- /generated:x -->b"


def test_bust_cache_versions_assets(world):
    site = world / "site"
    site.mkdir()
    (site / "app.js").write_text("let a = 1;", encoding="utf-8")
    (site / "style.css").write_text("body {}", encoding="utf-8")
    (site / "index.html").write_text('<link href="style.css?v=old"><script src="app.js"></script>', encoding="utf-8")
    report.bust_cache()
    first = (site / "index.html").read_text(encoding="utf-8")
    assert "style.css?v=old" not in first and 'src="app.js?v=' in first
    (site / "app.js").write_text("let a = 2;", encoding="utf-8")
    report.bust_cache()
    assert (site / "index.html").read_text(encoding="utf-8") != first
