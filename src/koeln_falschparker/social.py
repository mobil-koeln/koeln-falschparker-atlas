"""Social-Preview-Bild für GitHub (1280 × 640 px), Aufbau wie in den anderen mobil-koeln-Projekten."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import PathPatch  # noqa: E402
from matplotlib.path import Path as MplPath  # noqa: E402

from . import geo  # noqa: E402
from .charts import CARD, KX, MUTED, PANEL, TEXT, TEXT2, ramp  # noqa: E402
from .config import ROT, root  # noqa: E402
from .report import Zahlen  # noqa: E402

W, H = 1280, 640
MAP_BOX = (775, 102, 1195, 537)  # Pixel (links, oben, rechts, unten): dieselbe Fläche wie bei kvb-rad-analyse


def _patch(geom, **kw) -> PathPatch:
    polys = getattr(geom, "geoms", [geom])
    return PathPatch(MplPath.make_compound_path(*[MplPath(np.asarray(p.exterior.coords)[:, :2], closed=True)
                                                  for p in polys]), **kw)


def build(path: Path | None = None) -> Path:
    path = path or root() / "docs" / "social.png"
    z = Zahlen()
    values = {nr: v for (nr, _), v in z.fokus_by_district(z.y).items()}
    vmax = max(values.values(), default=1)
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=CARD)
    bar = fig.add_axes([0, 0, 0.012, 1])
    bar.set_axis_off()
    bar.add_patch(plt.Rectangle((0, 0), 1, 1, color=ROT, transform=bar.transAxes))

    x, top = 0.06, 0.75
    fig.text(x, top, "Falschparker-Atlas", fontsize=39, fontweight="bold", color=TEXT, va="top")
    fig.text(x, top - 0.105, "Köln", fontsize=40, fontweight="bold", color=ROT, va="top")
    for text, color, dy in [
        ("Wo wird auf Gehwegen und Radwegen", TEXT2, 0.0),
        (f"verwarnt? Alle Jahre seit {z.first}.", TEXT2, 0.048),
        ("Offene Daten der Stadt Köln", MUTED, 0.115),
    ]:
        fig.text(x, top - 0.26 - dy, text, fontsize=17, color=color, va="top")
    fig.text(x, 0.235, "github.com/mobil-koeln/koeln-falschparker-atlas", fontsize=13, color=MUTED, va="bottom")

    outline = geo.city_outline()
    minx, miny, maxx, maxy = outline.bounds
    left, upper, right, lower = MAP_BOX
    scale = min((right - left) / ((maxx - minx) * KX), (lower - upper) / (maxy - miny))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    x0 = (minx + maxx) / 2 - (left + right) / 2 / scale / KX
    y0 = (miny + maxy) / 2 - (H - (upper + lower) / 2) / scale
    props, geoms = geo.load()
    for p, g in zip(props.itertuples(), geoms):
        v = values.get(p.nummer, 0)
        ax.add_patch(_patch(g, facecolor=ramp(math.sqrt(v / vmax)) if v else PANEL, edgecolor=CARD, linewidth=0.6))
    ax.add_patch(_patch(outline, facecolor="none", edgecolor=TEXT2, linewidth=1.4))
    ax.set_xlim(x0, x0 + W / scale / KX)
    ax.set_ylim(y0, y0 + H / scale)

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, format="png", dpi=100, facecolor=CARD)
    plt.close(fig)
    return path
