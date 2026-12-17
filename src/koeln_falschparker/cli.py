"""Kommandozeile: uv run falschparker <befehl>."""

from __future__ import annotations

import argparse
import sys


def cmd_fetch(args):
    from . import quellen

    for year, status in quellen.fetch_years(args.bis):
        print(f"{year}: {status}")
    print(f"Tatbestandskatalog: {quellen.fetch_bkat()}")
    print(f"Adressen: {quellen.fetch_addresses():,}")


def cmd_build(args):
    from . import auswertung

    auswertung.build([int(y) for y in args.jahre] or None)


def cmd_report(_):
    from . import report

    report.build()
    print("README.md, docs/images und site/data aktualisiert")


def cmd_geo(_):
    from . import geo

    print(f"{geo.download()} Stadtteile gespeichert: {geo.geo_path()}")


def cmd_social(_):
    from . import social

    print(f"Social-Preview gespeichert: {social.build()}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="falschparker", description="Falschparker-Atlas Köln")
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="Bußgelddaten, Tatbestandskatalog und Adressen in .cache/ laden")
    f.add_argument("--bis", type=int, help="letztes Jahr, das gesucht wird (Standard: laufendes Jahr)")
    f.set_defaults(func=cmd_fetch)
    b = sub.add_parser("build", help="Rohdaten zu den Tabellen in data/ zählen")
    b.add_argument("jahre", nargs="*", help="nur diese Jahre (Standard: alle in data/quellen.csv)")
    b.set_defaults(func=cmd_build)
    sub.add_parser("report", help="Grafiken, README und Daten der Website erzeugen").set_defaults(func=cmd_report)
    sub.add_parser("geo", help="Stadtteile vom Geoportal Köln laden").set_defaults(func=cmd_geo)
    sub.add_parser("social", help="Social-Preview-Bild für GitHub erzeugen").set_defaults(func=cmd_social)
    args = p.parse_args(argv)
    return args.func(args) or 0


if __name__ == "__main__":
    sys.exit(main())
