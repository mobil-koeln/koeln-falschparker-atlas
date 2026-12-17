"""Stadtteile der Stadt Köln (Geoportal) als Grundlage der Karten."""

from __future__ import annotations

import json
from functools import lru_cache

import pandas as pd
import requests
import shapely
from shapely.geometry import mapping, shape

from .config import GEO_URL, USER_AGENT, data_dir


def geo_path():
    return data_dir() / "geo" / "stadtteile.geojson"


def download() -> int:
    """Lädt die 86 Stadtteile, vereinfacht sie leicht und speichert sie als GeoJSON."""
    r = requests.get(GEO_URL, timeout=60, headers={"User-Agent": USER_AGENT})
    r.raise_for_status()
    src = r.json()
    features = []
    for f in src["features"]:
        geom = shape(f["geometry"]).simplify(0.00003, preserve_topology=True)
        geom = shapely.set_precision(geom, 0.00001)
        p = f["properties"]
        features.append(
            {
                "type": "Feature",
                "properties": {
                    "nummer": str(p["nummer"]),
                    "name": p["name"],
                    "nr_stadtbezirk": str(p["nr_stadtbezirk"]),
                    "stadtbezirk": p["stadtbezirk"],
                },
                "geometry": mapping(geom),
            }
        )
    features.sort(key=lambda f: int(f["properties"]["nummer"]))
    path = geo_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    load.cache_clear()
    city_outline.cache_clear()
    return len(features)


@lru_cache(maxsize=1)
def load() -> tuple[pd.DataFrame, list]:
    """Tabelle der Stadtteile (nummer, name, nr_stadtbezirk, stadtbezirk) und ihre Geometrien."""
    data = json.loads(geo_path().read_text(encoding="utf-8"))
    props = pd.DataFrame([f["properties"] for f in data["features"]])
    geoms = [shape(f["geometry"]) for f in data["features"]]
    return props, geoms


def dissolve(geoms):
    """Vereinigt Polygone ohne die Haarrisse, die die Vereinfachung zwischen Nachbarn lässt."""
    eps = 0.0002
    u = shapely.union_all([g.buffer(eps, join_style="mitre") for g in geoms]).buffer(-eps, join_style="mitre")
    polys = getattr(u, "geoms", [u])
    return shapely.MultiPolygon([shapely.Polygon(p.exterior) for p in polys if p.area > 1e-6])


@lru_cache(maxsize=1)
def city_outline():
    _, geoms = load()
    return dissolve(geoms)
