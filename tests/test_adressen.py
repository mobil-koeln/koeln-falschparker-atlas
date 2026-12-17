from conftest import ADRESSEN

from koeln_falschparker.adressen import Geocoder, house_number, street_key, tidy_name
from koeln_falschparker.einlesen import split_tatort

STADTTEILE = {"301": ("Ehrenfeld", "Ehrenfeld"), "401": ("Bickendorf", "Ehrenfeld"), "101": ("Altstadt/Süd", "Innenstadt"),
              "201": ("Rodenkirchen", "Rodenkirchen"), "701": ("Porz", "Porz")}


def gc():
    return Geocoder(ADRESSEN, STADTTEILE)


def test_street_key_ignores_spelling():
    assert street_key("Neven-DuMont-Straße") == street_key("NEVEN-DU MONT-STR.") == "nevendumontstr"


def test_house_number():
    assert house_number("105-109") == (105, "")
    assert house_number("99A") == (99, "a")
    assert house_number("") is None


def test_split_tatort():
    assert split_tatort("Siegburger Str. 39/41") == ("Siegburger Str.", "39/41")
    assert split_tatort("Siegburger Str.  ") == ("Siegburger Str.", "")
    assert split_tatort("Kalker Hauptstr. 99A") == ("Kalker Hauptstr.", "99A")


def test_exact_and_nearest_number():
    g = gc()
    assert g.lookup("VENLOER STR.", "10").stadtteil == "301"
    assert g.lookup("Venloer Str.", "16").stadtteil == "301"  # nächste gerade Nummer: 12
    assert g.lookup("Venloer Str.", "300").stadtteil == "401"


def test_street_in_two_parts_without_number_keeps_bezirk_only():
    o = gc().lookup("Venloer Str.", "")
    assert (o.strasse, o.stadtteil, o.stadtbezirk) == ("Venloer Str.", "", "Ehrenfeld")


def test_broken_umlauts_and_district_suffix():
    g = gc()
    assert g.lookup("Z?LPICHER STR", "5").strasse == "Zülpicher Str."
    o = g.lookup("KIRCHSTR. RO", "")
    assert (o.strasse, o.stadtteil) == ("Kirchstr. (Rodenkirchen)", "201")
    assert g.lookup("Kirchstr. (Porz)", "1").stadtteil == "701"
    assert g.lookup("Kirchstr.", "1").stadtteil == "101"


def test_unknown_street():
    o = gc().lookup("OVERSBURGSTR.", "")
    assert (o.strasse, o.im_verzeichnis, o.stadtteil) == ("Oversburgstr.", False, "")
    assert tidy_name("TERMINAL 2 ABFLUG") == "Terminal 2 Abflug"


def test_centroid_uses_display_name():
    g = gc()
    assert g.centroid("Kirchstr. (Porz)") == (7.06, 50.88)
    assert g.centroid("Venloer Str.") is not None
