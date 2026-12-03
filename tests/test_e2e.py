"""Browsertests: jedes Modul mit richtigen und falschen Antworten.

Läuft in Chromium, WebKit und WebKit mit iPad-Viewport (Touch).
Jeder Test prüft am Ende: keine Konsolenfehler, keine Anfragen nach außen.
"""
import json

import pytest

from conftest import ASPEKTE, KEY, SZENEN, WERKSTATT

GERAETE = {
    "chromium": ("chromium", {"viewport": {"width": 1280, "height": 900}}),
    "webkit": ("webkit", {"viewport": {"width": 1280, "height": 900}}),
    "webkit-ipad": ("webkit", "iPad (gen 7)"),
}


@pytest.fixture(scope="session")
def browser_pool(pw):
    pool = {}
    yield pool
    for b in pool.values():
        b.close()


def kontext(pw, pool, name, **extra):
    engine, opts = GERAETE[name]
    if engine not in pool:
        pool[engine] = getattr(pw, engine).launch()
    if isinstance(opts, str):
        opts = dict(pw.devices[opts])
        opts.pop("default_browser_type", None)
    return pool[engine].new_context(**dict(opts, **extra))


class Beobachter:
    def __init__(self, pg):
        self.fehler, self.extern = [], []
        pg.on("console", lambda m: self.fehler.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: self.fehler.append(str(e)))
        pg.on("request", lambda r: None if r.url.startswith(("file:", "data:", "about:")) else self.extern.append(r.url))

    def pruefen(self):
        assert not self.fehler, self.fehler
        assert not self.extern, self.extern


@pytest.fixture(params=list(GERAETE))
def seite(request, pw, browser_pool):
    ctx = kontext(pw, browser_pool, request.param)
    pg = ctx.new_page()
    pg.set_default_timeout(10000)
    beo = Beobachter(pg)
    pg.goto(WERKSTATT.as_uri())
    yield pg
    ctx.close()
    beo.pruefen()


def zustand(pg):
    raw = pg.evaluate(f"localStorage.getItem('{KEY}')")
    return json.loads(raw) if raw else None


def starte(pg, mid, sz):
    pg.click(f'[data-m="{mid}"]')
    pg.click(f'[data-s="{sz}"]')


def titel(pg):
    return pg.locator("#h").inner_text().strip()


# ---------------------------------------------------------------- Startseite

def test_startseite(seite):
    assert seite.locator("h1").inner_text() == "Szenen-Werkstatt"
    assert seite.locator("a.zu1").get_attribute("href") == "index.html"
    assert seite.locator("[data-m]").count() == 5
    namen = seite.locator(".tile h2").all_inner_texts()
    assert namen[:5] == ["Beleg-Detektiv", "Satzbaukasten", "Deutungshypothese wählen", "Fehlerjagd", "Szenen-Werkstatt"]
    assert "nur auf diesem Gerät" in seite.locator("footer").inner_text()
    for sz in SZENEN:
        seite.click(f'[data-l="{sz}"]')
        assert titel(seite).startswith(sz)
        assert "Die Zeilennummern gelten nur für diese App" in seite.locator(".hinweis").inner_text()
        seite.click("#bk")


def test_szenentext_darstellung(seite, szenen):
    for sz in SZENEN:
        seite.click(f'[data-l="{sz}"]')
        n = seite.locator(".z").count()
        assert n == len(szenen[sz]), sz
        assert seite.locator(".z").last.locator(".nr").inner_text().replace("Zeile", "").strip() == str(n)
        # Nebentext kursiv, Sprecher hervorgehoben
        assert seite.locator(".nt").first.evaluate("e => getComputedStyle(e).fontStyle") == "italic"
        assert seite.locator(".sp").count() > 5
        seite.click("#bk")


# ---------------------------------------------------------------- Modul 1

def waehle_zeile(pg, n):
    pg.click(f'.z[data-n="{n}"]')


def test_m1_richtig_falsch_teilweise_und_wiederholung(seite, daten):
    sz = "II,10"
    items = [b for b in daten["belegDetektiv"] if b["szene"] == sz]
    starte(seite, "m1", sz)
    n_zeilen = seite.locator(".z").count()

    def soll(it):
        return {z for s in it["stellen"] for z in range(s["von"], s["bis"] + 1)}

    # 1. richtig
    it = items[0]
    assert titel(seite) == it["behauptung"]
    waehle_zeile(seite, it["stellen"][0]["von"])
    assert "1 Zeile gewählt" in seite.locator("#anz").inner_text()
    seite.click("#pr")
    assert seite.locator(".fb.ok").is_visible()
    assert seite.locator(".z.ok").count() == 1
    seite.click("#nx")

    # 2. falsch: weit weg von allen richtigen Stellen
    it = items[1]
    assert titel(seite) == it["behauptung"]
    s = soll(it)
    weit = next(n for n in range(2, n_zeilen + 1) if all(abs(n - x) > 2 for x in s))
    waehle_zeile(seite, weit)
    seite.click("#pr")
    fb = seite.locator(".fb.bad")
    assert fb.is_visible()
    assert f"Z. {weit}" in fb.inner_text() and "knapp daneben" not in fb.inner_text()
    assert seite.locator(".z.soll").count() == len(s)
    assert it["erklaerung"] in fb.inner_text()
    seite.click("#nx")

    # 3. teilweise: eine richtige und eine direkt daneben liegende falsche Zeile
    it = items[2]
    s = soll(it)
    a = it["stellen"][0]["von"]
    nachbar = next(x for x in (a - 1, it["stellen"][0]["bis"] + 1) if x not in s and 1 <= x <= n_zeilen)
    waehle_zeile(seite, a)
    waehle_zeile(seite, nachbar)
    seite.click("#pr")
    assert seite.locator(".fb.teil").is_visible()
    assert "knapp daneben" in seite.locator(".fb.teil").inner_text()
    seite.click("#nx")

    # Rest richtig
    for it in items[3:]:
        assert titel(seite) == it["behauptung"]
        waehle_zeile(seite, it["stellen"][-1]["bis"])
        seite.click("#pr")
        assert seite.locator(".fb.ok").is_visible()
        seite.click("#nx")

    # Wiederholung der beiden falschen Aufgaben
    for it in (items[1], items[2]):
        assert "Wiederholung" in seite.locator(".head").inner_text()
        assert titel(seite) == it["behauptung"]
        waehle_zeile(seite, it["stellen"][0]["von"])
        seite.click("#pr")
        assert seite.locator(".fb.ok").is_visible()
        seite.click("#nx")

    assert titel(seite) == "Runde geschafft"
    assert seite.locator(".big").inner_text() == f"{len(items) - 2} / {len(items)}"
    assert len(zustand(seite)["m1"]) == len(items)


def test_m1_tastatur(seite, daten):
    sz = "III,5"
    it = [b for b in daten["belegDetektiv"] if b["szene"] == sz][0]
    starte(seite, "m1", sz)
    ziel = it["stellen"][0]["von"]
    erste = seite.locator('.z[tabindex="0"]')
    assert erste.get_attribute("data-n") == "1"
    erste.focus()
    seite.keyboard.press("End")
    assert seite.evaluate("document.activeElement.dataset.n") == str(seite.locator(".z").count())
    seite.keyboard.press("Home")
    for _ in range(ziel - 1):
        seite.keyboard.press("ArrowDown")
    assert seite.evaluate("document.activeElement.dataset.n") == str(ziel)
    seite.keyboard.press("Space")
    assert seite.locator(f'.z[data-n="{ziel}"]').get_attribute("aria-selected") == "true"
    # Fokus ist sichtbar
    assert seite.evaluate("getComputedStyle(document.activeElement).outlineStyle") != "none"
    seite.locator("#pr").focus()
    seite.keyboard.press("Enter")
    assert seite.locator(".fb.ok").is_visible()
    assert seite.evaluate("document.activeElement.id") == "nx"


# ---------------------------------------------------------------- Modul 2

def baue_satz(pg, it, falsch_bei=None):
    """Wählt die richtigen Bausteine, bei falsch_bei einen fehlerhaften. Gibt dessen Index zurück."""
    gewaehlt = None
    for n, b in enumerate(it["bausteine"]):
        j = next(i for i, o in enumerate(b["optionen"]) if o.get("richtig"))
        if n == falsch_bei:
            j = gewaehlt = next(i for i, o in enumerate(b["optionen"]) if not o.get("richtig"))
        pg.check(f'input[name="b{n}"][value="{j}"]')
    return gewaehlt


def test_m2_satzbaukasten(seite, daten):
    sz = "II,4"
    items = [a for a in daten["satzbaukasten"] if a["szene"] == sz]
    assert [a["typ"] for a in items] == ["satz", "satz", "satz", "aspekt", "aspekt"]
    starte(seite, "m2", sz)

    # Satz 1 richtig
    it = items[0]
    assert titel(seite) == it["auftrag"]
    assert seite.locator("#pr").is_disabled()
    baue_satz(seite, it)
    richtig = " ".join(next(o["text"] for o in b["optionen"] if o.get("richtig")) for b in it["bausteine"])
    assert seite.locator("#vs").inner_text() == richtig
    seite.click("#pr")
    assert seite.locator(".fb.ok").is_visible()
    assert "eine mögliche Formulierung" in seite.locator(".fb.ok").inner_text()
    seite.click("#nx")

    # Satz 2 mit typischem Fehler im ersten Baustein
    it = items[1]
    j = baue_satz(seite, it, falsch_bei=0)
    seite.click("#pr")
    assert seite.locator(".fb.bad").is_visible()
    e0 = seite.locator("#e0").inner_text()
    assert ("Fehler: " + it["bausteine"][0]["optionen"][j]["fehler"]) in e0 and "Besser:" in e0
    assert seite.locator("label.opt.bad").count() == 1
    seite.click("#nx")

    # Satz 3 richtig
    baue_satz(seite, items[2])
    seite.click("#pr")
    assert seite.locator(".fb.ok").is_visible()
    seite.click("#nx")

    # Aspektaufgabe richtig, dann falsch
    seite.click(f'[data-a="{items[3]["loesung"]}"]')
    assert seite.locator(".fb.ok").is_visible()
    seite.click("#nx")
    falsch = next(a for a in ASPEKTE if a != items[4]["loesung"])
    seite.click(f'[data-a="{falsch}"]')
    assert "Gesucht war" in seite.locator(".fb.bad").inner_text()
    seite.click("#nx")

    # Wiederholung
    assert "Wiederholung" in seite.locator(".head").inner_text()
    baue_satz(seite, items[1])
    seite.click("#pr")
    assert seite.locator(".fb.ok").is_visible()
    seite.click("#nx")
    seite.click(f'[data-a="{items[4]["loesung"]}"]')
    seite.click("#nx")
    assert seite.locator(".big").inner_text() == "3 / 5"


# ---------------------------------------------------------------- Modul 3

def test_m3_hypothesen(seite, daten):
    starte(seite, "m3", "II,4")
    h = next(x for x in daten["hypothesen"] if x["szene"] == "II,4")
    beste = next(i for i, o in enumerate(h["optionen"]) if o.get("beste"))
    seite.click(f'[data-j="{beste}"]')
    fb = seite.locator(".fb.ok")
    assert fb.is_visible()
    assert fb.locator("li").count() == len(h["optionen"])
    assert "eine mögliche Deutung" in fb.inner_text()
    for o in h["optionen"]:
        assert o["erklaerung"] in fb.inner_text()
    seite.click("#nx")
    h2 = next(x for x in daten["hypothesen"] if x["szene"] == "II,10")
    schlecht = next(i for i, o in enumerate(h2["optionen"]) if not o.get("beste"))
    seite.click(f'[data-j="{schlecht}"]')
    fb = seite.locator(".fb.bad")
    assert fb.is_visible()
    assert h2["optionen"][schlecht]["schwaeche"] in fb.inner_text()
    assert "deine Wahl" in fb.inner_text()
    assert zustand(seite)["m3"] == {"II,4": True, "II,10": False}


# ---------------------------------------------------------------- Modul 4

def test_m4_fehlerjagd(seite, daten):
    sz = "II,4"
    t = next(x for x in daten["fehlerjagd"] if x["szene"] == sz)
    fehler = [(i, a) for i, a in enumerate(t["abschnitte"]) if isinstance(a, dict) and "falsch" in a]
    korrekt_mit_hinweis = next(i for i, a in enumerate(t["abschnitte"]) if isinstance(a, dict) and "hinweis" in a)
    starte(seite, "m4", sz)
    assert f"{len(fehler)} Fehler" in seite.locator("#app").inner_text()
    assert seite.locator(".ch").count() == len(t["abschnitte"])

    # Runde 1: alle Fehler markiert, einer falsch benannt, eine korrekte Stelle fälschlich markiert
    for i, _ in fehler:
        seite.click(f'.ch[data-i="{i}"]')
    seite.click(f'.ch[data-i="{korrekt_mit_hinweis}"]')
    assert seite.locator("#pr").is_disabled()
    for k, (i, a) in enumerate(fehler):
        typ = a["typ"] if k else ("wertung" if a["typ"] != "wertung" else "tempus")
        seite.select_option(f'#ml select[data-i="{i}"]', typ)
    seite.select_option(f'#ml select[data-i="{korrekt_mit_hinweis}"]', "tempus")
    seite.click("#pr")
    fb = seite.locator("#fb .fb.teil")
    assert fb.is_visible()
    txt = fb.inner_text()
    assert f"Gefunden: {len(fehler)} von {len(fehler)} Fehlern, davon {len(fehler) - 1}" in txt
    assert t["abschnitte"][korrekt_mit_hinweis]["hinweis"] in txt
    assert "eine mögliche Formulierung" in txt
    for _, a in fehler:
        assert a["richtig"] in seite.locator("mark.korr").all_inner_texts()

    # Runde 2: alles richtig, Markieren auch per Tastatur
    seite.click("#ag")
    for i, a in fehler:
        seite.locator(f'.ch[data-i="{i}"]').focus()
        seite.keyboard.press("Space")
        seite.select_option(f'#ml select[data-i="{i}"]', a["typ"])
    seite.click("#pr")
    assert "Alle Fehler gefunden und richtig benannt." in seite.locator("#fb .fb.ok").inner_text()
    assert zustand(seite)["m4"][sz]["fertig"] is True


def test_m4_uebersehene_fehler(seite, daten):
    sz = "IV,3"
    t = next(x for x in daten["fehlerjagd"] if x["szene"] == sz)
    i, a = next((i, a) for i, a in enumerate(t["abschnitte"]) if isinstance(a, dict) and "falsch" in a)
    starte(seite, "m4", sz)
    seite.click(f'.ch[data-i="{i}"]')
    seite.select_option(f'#ml select[data-i="{i}"]', a["typ"])
    seite.click("#pr")
    assert seite.locator(".badge.bad", has_text="übersehen").count() == sum(
        1 for x in t["abschnitte"] if isinstance(x, dict) and "falsch" in x) - 1


# ---------------------------------------------------------------- Modul 5

def werkstatt_bis_schritt3(pg, daten, sz):
    w = daten["werkstatt"][sz]
    starte(pg, "m5", sz)
    assert pg.locator(".step").nth(1).is_disabled()
    for i, b in enumerate(w["einordnung"]):
        if b["richtig"]:
            pg.check(f'.opts input[value="{i}"]')
    pg.click("#pr")
    assert pg.locator(".fb.ok").is_visible()
    pg.click("#wt")
    for p in w["phasen"][1:]:
        pg.click(f'.z[data-n="{p["ab"]}"]')
    assert pg.locator("#anz").inner_text().startswith(f"{len(w['phasen'])} Phasen")
    pg.click("#pr")
    assert "stimmt mit dem Muster überein" in pg.locator(".fb.ok").inner_text()
    assert "eine mögliche Deutung" in pg.locator(".fb.ok").inner_text()
    pg.click("#wt")
    return w


def test_m5_ganzer_durchlauf(seite, daten):
    sz = "II,10"
    w = werkstatt_bis_schritt3(seite, daten, sz)
    # Schritt 3: genau drei Aspekte
    assert seite.locator("#wt").is_disabled()
    for a in w["empfohlen"]:
        seite.check(f'.opts input[value="{a}"]')
    rest = [a for a in ASPEKTE if a not in w["empfohlen"]]
    for a in rest:
        assert seite.locator(f'.opts input[value="{a}"]').is_disabled()
    seite.click("#wt")
    # Schritt 4: eigene Sätze
    assert seite.locator("textarea").count() == 3
    assert seite.locator("#wt").is_disabled()
    eigene = {}
    for a in w["empfohlen"]:
        eigene[a] = f"Mein Satz zu {a}: Marinelli spricht von einer „Gnade“ (II,10, Z. 9), was seine Taktik zeigt."
        seite.fill(f"#t-{a}", eigene[a])
    assert seite.locator("#wt").is_enabled()
    seite.click("#wt")
    # Schritt 5: Selbstabgleich ohne automatische Bewertung
    assert seite.locator(".fb").count() == 0
    assert seite.locator(".badge.gold", has_text="eine mögliche Deutung").count() == 3
    for a in w["empfohlen"]:
        assert eigene[a] in seite.locator("#app").inner_text()
        assert w["muster"][a] in seite.locator("#app").inner_text()
    boxen = seite.locator("fieldset input[type=checkbox]")
    assert boxen.count() == 12
    boxen.nth(0).check()
    boxen.nth(1).check()
    seite.click("#kp")
    assert seite.locator("#ks").inner_text().strip()
    # Druckansicht
    seite.click("#dr")
    druck = seite.locator("article.druck")
    for a in w["empfohlen"]:
        assert eigene[a] in druck.inner_text()
    assert "erledigt" in druck.inner_text()
    seite.emulate_media(media="print")
    assert seite.locator("header.top").is_hidden()
    assert seite.locator(".noprint").first.is_hidden()
    seite.emulate_media(media="screen")
    seite.click("#bk")
    seite.click("#fe")
    st = zustand(seite)["m5"][sz]
    assert st["fertig"] is True and st["text"] == eigene and st["check"][w["empfohlen"][0]][:2] == [True, True]
    # Nach dem Neuladen ist alles noch da
    seite.reload()
    assert "1 von 4 geschafft" in seite.locator(".tile", has=seite.locator('[data-m="m5"]')).inner_text()
    starte(seite, "m5", sz)
    seite.locator(".step").nth(3).click()
    assert seite.locator(f"#t-{w['empfohlen'][0]}").input_value() == eigene[w["empfohlen"][0]]


def test_m5_falsche_einordnung_und_grenzen(seite, daten):
    sz = "IV,3"
    w = daten["werkstatt"][sz]
    starte(seite, "m5", sz)
    r = next(i for i, b in enumerate(w["einordnung"]) if b["richtig"])
    f = next(i for i, b in enumerate(w["einordnung"]) if not b["richtig"])
    seite.check(f'.opts input[value="{r}"]')
    seite.check(f'.opts input[value="{f}"]')
    seite.click("#pr")
    fb = seite.locator(".fb.teil")
    assert "und 1 unpassende" in fb.inner_text()
    assert seite.locator("label.opt.soll").count() == sum(1 for b in w["einordnung"] if b["richtig"]) - 1
    seite.click("#neu")
    assert seite.locator(".opts input:checked").count() == 0
    seite.check(f'.opts input[value="{r}"]')
    seite.click("#pr")
    seite.click("#wt")
    # Schritt 2: eine Grenze knapp daneben (zählt), eine ohne Gegenstück
    ab = [p["ab"] for p in w["phasen"]]
    knapp = ab[1] + 2
    n = seite.locator(".z").count()
    frei = next(x for x in range(n, 1, -1) if all(abs(x - y) > 3 for y in ab))
    seite.click(f'.z[data-n="{knapp}"]')
    seite.click(f'.z[data-n="{frei}"]')
    seite.click(f'.z[data-n="{frei}"]')  # zweimal tippen entfernt die Grenze
    seite.click(f'.z[data-n="{frei}"]')
    seite.click("#pr")
    fb = seite.locator(".fb.teil")
    assert f"1 von {len(ab) - 1} Grenzen" in fb.inner_text()
    assert f"deine Grenze bei Z. {knapp} passt" in fb.inner_text()
    assert f"Bei Z. {frei} setzt das Muster keine Grenze" in fb.inner_text()


def test_m5_loeschen(seite, daten):
    sz = "III,5"
    werkstatt_bis_schritt3(seite, daten, sz)
    assert zustand(seite)["m5"][sz]["grenzenOk"] is True
    seite.click("#bk")
    seite.click("#bk")
    seite.click("#rs")
    assert seite.locator("[role=dialog]").is_visible()
    seite.click("#mnein")
    assert zustand(seite)["m5"][sz]
    seite.click("#rs")
    seite.click("#mja")
    assert zustand(seite)["m5"] == {}


# ---------------------------------------------------------------- Darstellung

HANDYS = {"webkit": "iPhone 13", "chromium": "Pixel 7"}


@pytest.mark.parametrize("engine", list(HANDYS))
def test_handy_lesbarkeit(pw, browser_pool, engine):
    if engine not in browser_pool:
        browser_pool[engine] = getattr(pw, engine).launch()
    opts = dict(pw.devices[HANDYS[engine]])
    opts.pop("default_browser_type", None)
    ctx = browser_pool[engine].new_context(**opts)
    pg = ctx.new_page()
    beo = Beobachter(pg)
    pg.goto(WERKSTATT.as_uri())
    for sz in SZENEN:
        pg.click(f'[data-l="{sz}"]')
        info = pg.evaluate("""() => {
            const tx = [...document.querySelectorAll('.z .tx')];
            const nr = [...document.querySelectorAll('.z .nr')];
            return {
              min: Math.min(...tx.map(e => parseFloat(getComputedStyle(e).fontSize))),
              abgeschnitten: nr.filter(e => e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().left < 0).length,
              ueberlappt: nr.filter(e => e.getBoundingClientRect().right > e.nextElementSibling.getBoundingClientRect().left + 0.5).length,
              breite: document.documentElement.scrollWidth - window.innerWidth
            };
        }""")
        assert info["min"] >= 17, (sz, info)
        assert info["abgeschnitten"] == 0 and info["ueberlappt"] == 0, (sz, info)
        assert info["breite"] <= 0, (sz, info)
        pg.click("#bk")
    # Auch in einer Übung bleibt die Seite ohne waagrechtes Scrollen
    for mid, sz in (("m1", "IV,3"), ("m4", "II,10")):
        starte(pg, mid, sz)
        assert pg.evaluate("document.documentElement.scrollWidth - window.innerWidth") <= 0, mid
        pg.click("#bk")
        pg.click("#bk")
    ctx.close()
    beo.pruefen()


@pytest.mark.parametrize("schema,farbe", [("light", "rgb(255, 255, 255)"), ("dark", "rgb(19, 11, 13)")])
def test_hell_und_dunkel(pw, browser_pool, schema, farbe):
    ctx = kontext(pw, browser_pool, "webkit", color_scheme=schema)
    pg = ctx.new_page()
    pg.goto(WERKSTATT.as_uri())
    assert pg.evaluate("getComputedStyle(document.body).backgroundColor") == farbe
    ctx.close()


def test_reduzierte_bewegung(pw, browser_pool):
    ctx = kontext(pw, browser_pool, "chromium", reduced_motion="reduce")
    pg = ctx.new_page()
    pg.goto(WERKSTATT.as_uri())
    starte(pg, "m1", "II,4")
    assert pg.evaluate("getComputedStyle(document.querySelector('.prog i')).transitionDuration") == "0s"
    ctx.close()


def test_ohne_speicher(pw, browser_pool):
    """Wenn localStorage gesperrt ist (z. B. privater Modus), läuft die App trotzdem."""
    ctx = kontext(pw, browser_pool, "webkit")
    ctx.add_init_script("""
        Object.defineProperty(window, 'localStorage', { get() { throw new Error('gesperrt'); } });
    """)
    pg = ctx.new_page()
    beo = Beobachter(pg)
    pg.goto(WERKSTATT.as_uri())
    starte(pg, "m3", "III,5")
    pg.locator("[data-j]").first.click()
    assert pg.locator(".fb").is_visible()
    ctx.close()
    beo.pruefen()
