"""Datentests: Zeilenangaben, Lösungen, verbotene Inhalte, Schreibregeln."""
import re

import pytest

from conftest import ASPEKTE, QREF, REF, ROOT, SZENEN, WERKSTATT, alle_texte, bereich

# Verbotene Zeichenfolgen werden zusammengesetzt, damit sie in dieser Datei nicht wörtlich stehen.
VERBOTEN = ["III" + ",8", "III" + ", 8", "III" + ".8", "Achter" + " Auftritt",
            "Klau" + "sur", "klau" + "sur", "Übungs" + "klau" + "sur"]
DOKUMENTE = ["werkstatt.html", "README.md", "PLAN.md", "ENTSCHEIDUNGEN.md", "QUELLEN.md", "PRUEFLISTE.md"]
STRICHE = ["–", "—", "‒", "―"]


def fehlerjagd_falsch_beleg(daten):
    """Pfade der absichtlich falschen Belege in der Fehlerjagd."""
    pf = set()
    for i, t in enumerate(daten["fehlerjagd"]):
        for j, a in enumerate(t["abschnitte"]):
            if isinstance(a, dict) and a.get("typ") == "beleg":
                pf.add(("fehlerjagd", i, "abschnitte", j, "falsch"))
    return pf


# ---------------------------------------------------------------- Szenen

def test_genau_die_vier_szenen(daten):
    assert list(daten["szenen"]) == SZENEN


def test_szenentext_aufbau(szenen, daten):
    for sz, s in szenen.items():
        assert len(s) > 40, sz
        assert s.roh[0].startswith("_") and s.roh[0].endswith("_"), "Zeile 1 ist die Personenangabe"
        sprecher_zeilen = 0
        for n, l in enumerate(s.roh, 1):
            assert l.count("_") % 2 == 0, f"{sz} Z. {n}: Nebentext nicht geschlossen"
            assert len(s.plain[n - 1]) <= 62, f"{sz} Z. {n} ist zu lang"
            m = re.match(r"^([A-ZÄÖÜ][a-zäöü]+(?: [A-ZÄÖÜ][a-zäöü]+)?): ", l)
            if m and m.group(1) in daten["szenen"][sz]["sprecher"]:
                sprecher_zeilen += 1
        assert sprecher_zeilen >= 10, sz


def test_zeilenhinweis_in_app():
    html = WERKSTATT.read_text(encoding="utf-8")
    assert "Die Zeilennummern gelten nur für diese App, in eurer Reclam-Ausgabe weichen sie ab." in html


# ---------------------------------------------------------------- Modul 1

def test_beleg_detektiv_stellen(daten, szenen):
    for b in daten["belegDetektiv"]:
        s = szenen[b["szene"]]
        assert b["aspekt"] in ASPEKTE
        assert b["stellen"], b["behauptung"]
        assert b["erklaerung"].strip()
        for st in b["stellen"]:
            a, z, q = st["von"], st["bis"], st["zitat"]
            assert 1 <= a <= z <= len(s), (b["szene"], st)
            assert s.steht_in(q, a, z), f"{b['szene']} Z. {a}-{z}: „{q}“ steht nicht dort"
            if z > a:  # Angabe ist knapp: nicht schon in weniger Zeilen
                assert not s.steht_in(q, a + 1, z) and not s.steht_in(q, a, z - 1), (b["szene"], st)


def test_beleg_detektiv_umfang(daten):
    for sz in SZENEN:
        bs = [b for b in daten["belegDetektiv"] if b["szene"] == sz]
        assert len(bs) >= 6, sz
        assert {b["aspekt"] for b in bs} == set(ASPEKTE), sz


# ---------------------------------------------------------------- Belege in allen Texten

def test_alle_belege_in_texten(daten, szenen):
    absichtlich_falsch = fehlerjagd_falsch_beleg(daten)
    geprueft = 0
    for pfad, t in alle_texte(daten):
        assert "Z. ?" not in t, pfad
        if pfad in absichtlich_falsch:
            continue
        for m in REF.finditer(t):
            a, b = bereich(m, 1)
            assert 1 <= a <= b <= len(szenen[m.group(1)]), (pfad, m.group(0))
        for m in QREF.finditer(t):
            sz, (a, b) = m.group(2), bereich(m)
            assert b - a <= 4, (pfad, m.group(0))
            assert szenen[sz].steht_in(m.group(1), a, b), f"{pfad}: „{m.group(1)}“ steht nicht in {sz}, Z. {a}-{b}"
            geprueft += 1
    assert geprueft > 80


def test_absichtlich_falsche_belege_sind_falsch(daten, szenen):
    for i, t in enumerate(daten["fehlerjagd"]):
        for a in t["abschnitte"]:
            if isinstance(a, dict) and a.get("typ") == "beleg":
                m = QREF.search(a["falsch"])
                if m:
                    sz, (x, y) = m.group(2), bereich(m)
                    assert not szenen[sz].steht_in(m.group(1), x, y), a["falsch"]
                else:
                    assert not REF.search(a["falsch"]), a["falsch"]
                r = QREF.search(a["richtig"])
                assert r, a["richtig"]
                assert szenen[r.group(2)].steht_in(r.group(1), *bereich(r)), a["richtig"]


# ---------------------------------------------------------------- Modul 2

def test_satzbaukasten(daten):
    for sz in SZENEN:
        aufg = [a for a in daten["satzbaukasten"] if a["szene"] == sz]
        saetze = [a for a in aufg if a["typ"] == "satz"]
        aspekt = [a for a in aufg if a["typ"] == "aspekt"]
        assert len(saetze) >= 3 and len(aspekt) >= 2, sz
        fehler = set()
        for a in saetze:
            assert a["aspekt"] in ASPEKTE
            assert [b["name"] for b in a["bausteine"]] == ["Beobachtung", "Beleg", "Deutung"]
            for b in a["bausteine"]:
                assert 3 <= len(b["optionen"]) <= 4, a["auftrag"]
                assert sum(1 for o in b["optionen"] if o.get("richtig")) == 1, (a["auftrag"], b["name"])
                for o in b["optionen"]:
                    assert o["erklaerung"].strip()
                    if not o.get("richtig"):
                        assert o["fehler"].strip()
                        fehler.add(o["fehler"])
        for a in aspekt:
            assert a["loesung"] in ASPEKTE and a["erklaerung"].strip()
        alle = " ".join(fehler)
        for typ in ["Unpassender Beleg", "Nacherzählung", "Persönliche Wertung", "Deutung ohne Bezug"]:
            assert typ in alle, (sz, typ)


# ---------------------------------------------------------------- Modul 3

def test_hypothesen(daten):
    erlaubt = {"zu allgemein", "nur inhaltlich", "nicht am Text belegbar", "zu eng"}
    assert sorted(h["szene"] for h in daten["hypothesen"]) == sorted(SZENEN)
    for h in daten["hypothesen"]:
        assert 3 <= len(h["optionen"]) <= 4
        assert sum(1 for o in h["optionen"] if o.get("beste")) == 1, h["szene"]
        for o in h["optionen"]:
            assert o["erklaerung"].strip()
            if not o.get("beste"):
                assert o["schwaeche"] in erlaubt


# ---------------------------------------------------------------- Modul 4

def woerter(t):
    return len(re.findall(r"[A-Za-zÄÖÜäöüß0-9]+(?:[-’'][A-Za-zÄÖÜäöüß]+)*", t))


def test_fehlerjagd(daten):
    arten = {f["id"] for f in daten["fehlerarten"]}
    assert arten == {"tempus", "beleg", "nacherzaehlung", "wertung", "basissatz", "konjunktiv"}
    benutzt = set()
    assert sorted(t["szene"] for t in daten["fehlerjagd"]) == sorted(SZENEN)
    for t in daten["fehlerjagd"]:
        fehler = [a for a in t["abschnitte"] if isinstance(a, dict) and "falsch" in a]
        assert 4 <= len(fehler) <= 6, t["szene"]
        for f in fehler:
            assert f["typ"] in arten and f["falsch"] != f["richtig"] and f["erklaerung"].strip()
            benutzt.add(f["typ"])
        def fassung(seite):
            return " ".join(a if isinstance(a, str) else a.get("text", a.get(seite)) for a in t["abschnitte"])
        for seite in ("falsch", "richtig"):
            n = woerter(fassung(seite))
            assert 120 <= n <= 200, (t["szene"], seite, n)
    assert benutzt == arten


# ---------------------------------------------------------------- Modul 5

def test_werkstatt(daten, szenen):
    assert daten["phasenSpielraum"] >= 1
    assert len(daten["checkliste"]) == 4
    cl = " ".join(daten["checkliste"])
    for w in ["Beleg", "Zeile", "Präsens", "nachzuerzählen", "Fachbegriff"]:
        assert w in cl
    for sz in SZENEN:
        w = daten["werkstatt"][sz]
        rich = [b for b in w["einordnung"] if b["richtig"]]
        assert rich and len(rich) < len(w["einordnung"]), sz
        assert all(b["erklaerung"].strip() for b in w["einordnung"])
        ab = [p["ab"] for p in w["phasen"]]
        assert ab[0] == 1 and ab == sorted(set(ab)) and len(ab) >= 3, sz
        for p in w["phasen"]:
            assert szenen[sz].startzeilen(p["anker"]) == [p["ab"]], (sz, p["anker"])
        assert set(w["muster"]) == set(ASPEKTE), sz
        assert len(w["empfohlen"]) == 3 and set(w["empfohlen"]) <= set(ASPEKTE)
        for a, t in w["muster"].items():
            assert QREF.search(t), (sz, a, "Mustersatz ohne Beleg")


# ---------------------------------------------------------------- Verbote und Schreibregeln

@pytest.mark.parametrize("datei", DOKUMENTE)
def test_keine_verbotenen_inhalte(datei):
    p = ROOT / datei
    assert p.exists(), datei
    t = p.read_text(encoding="utf-8")
    for v in VERBOTEN:
        assert v not in t, (datei, v)


def test_tests_ohne_verbotene_inhalte():
    for p in (ROOT / "tests").glob("*.py"):
        t = p.read_text(encoding="utf-8")
        for v in VERBOTEN:
            assert v not in t, (p.name, v)


def ohne_szenentexte(html):
    return re.sub(r"text: `.*?`", "text: ``", html, flags=re.S)


def test_keine_gedankenstriche_in_eigenen_texten(daten):
    html = ohne_szenentexte(WERKSTATT.read_text(encoding="utf-8"))
    for s in STRICHE:
        assert s not in html, f"Gedankenstrich in werkstatt.html: {html[html.find(s) - 40:html.find(s) + 20]!r}"
    for pfad, t in alle_texte(daten):
        assert not re.search(r"\s-\s", t), (pfad, t)


@pytest.mark.parametrize("datei", [d for d in DOKUMENTE if d.endswith(".md")])
def test_keine_gedankenstriche_in_dokumenten(datei):
    t = (ROOT / datei).read_text(encoding="utf-8")
    t = re.sub(r"```.*?```", "", t, flags=re.S)
    for s in STRICHE:
        assert s not in t, (datei, t[t.find(s) - 40:t.find(s) + 20])
    for n, zeile in enumerate(t.split("\n"), 1):
        z = re.sub(r"`[^`]*`", "", zeile.lstrip())
        z = re.sub(r"^(?:[-*]|\d+\.) ", "", z)  # Listenpunkte
        if z.startswith("|"):
            z = z.replace("|---", "").replace("---|", "")
        assert not re.search(r"\s-\s", z), (datei, n, zeile)


def test_keine_verbindungen_nach_aussen():
    html = WERKSTATT.read_text(encoding="utf-8")
    teil1 = (ROOT / "index.html").read_text(encoding="utf-8")
    csp = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html).group(1)
    csp1 = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', teil1).group(1)
    assert csp == csp1
    rest = html.replace("http://www.w3.org/2000/svg", "")
    assert "http://" not in rest and "https://" not in rest
    assert "<link" not in html and "@import" not in html and "@font-face" not in html
    assert not re.search(r"url\((?!data:)", html)
    assert "fetch(" not in html and "XMLHttpRequest" not in html and "sendBeacon" not in html
