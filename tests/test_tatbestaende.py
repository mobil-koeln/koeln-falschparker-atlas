import pytest

from koeln_falschparker.tatbestaende import base_code, classify, parse_bkat


@pytest.mark.parametrize("text,kategorie", [
    ("Sie parkten verbotswidrig auf dem Gehweg und behinderten +) dadurch Andere.", "Gehweg"),
    ("Sie hielten verbotswidrig auf dem Gehweg.", "Gehweg"),
    ("Sie parkten in einem Fußgängerbereich, der durch Zeichen <239/242.1, 242.2/250> gesperrt war.", "Gehweg"),
    ("Sie parkten auf einem unbeschilderten Radweg.", "Radweg"),
    ("Sie parkten verbotswidrig auf einem Schutzstreifen für den Radverkehr (Zeichen 340).", "Radweg"),
    ("Sie parkten auf einem Geh- und Radweg (Zeichen <240/241>).", "Geh- und Radweg"),
    ("Sie parkten <auf dem Gehweg/auf dem gemeinsamen Geh- und Radweg/ auf dem Gehweg eines getrennten Rad- und "
     "Gehwegs/im Bereich einer Fußgängerzone>, der durch Zeichen <239/240/241/242.1> gekennzeichnet war.",
     "Geh- und Radweg"),
    ("Sie behinderten +) durch das Abstellen eines Elektrokleinstfahrzeugs auf <dem Gehweg/der Radverkehrsanlage> "
     "Andere.", "E-Scooter"),
    # Verstöße gegen erlaubtes Gehwegparken zählen nicht als Parken auf dem Gehweg
    ("Sie parkten bei zulässigem Gehwegparken (Zeichen 315) nicht auf dem rechten Gehweg.", "Sonstiges"),
    ("Sie parkten auf einem Gehweg entgegen der durch Zeichen 315 vorgeschriebenen Aufstellungsart.", "Sonstiges"),
    ("Sie parkten im Bereich eines Parkscheinautomaten ohne gültigen Parkschein.", "Parkschein"),
    ("Sie parkten im absoluten Haltverbot (Zeichen 283).", "Haltverbot"),
    ("Sie parkten verbotswidrig im Bereich <einer Feuerwehranfahrtszone/ einer Feuerwehrzufahrt> (Zeichen 283 mit "
     "Zusatzzeichen).", "Feuerwehrzufahrt"),
    ("Sie parkten in einem Abstand von weniger als 5 Metern vor einem Fußgängerüberweg.", "Fußgängerüberweg"),
    ("Sie unterließen es, das Fahrzeug zur fälligen Hauptuntersuchung vorzuführen.", "Hauptuntersuchung"),
    (None, "Code nicht im Katalog"),
])
def test_classify(text, kategorie):
    assert classify(text) == kategorie


def test_base_code():
    assert base_code("142278.A") == "142278"
    assert base_code(" 112454 ") == "112454"


def test_parse_bkat_keeps_latest_version(tmp_path):
    p = tmp_path / "b.txt"
    old = "^".join(["112454", "Alter Text"] + [""] * 10 + ["2014-04-30", "2002-01-01", "", "", "4"])
    new = "^".join(["112454", "Sie parkten", "verbotswidrig auf dem Gehweg."] + [""] * 9
                   + ["2099-12-31", "2014-05-01", "", "", "4"])
    p.write_text("﻿" + new + "\n" + old + "\n", encoding="utf-8")
    assert parse_bkat(p) == {"112454": "Sie parkten verbotswidrig auf dem Gehweg."}
