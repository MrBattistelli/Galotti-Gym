"""Teil 1 funktioniert weiter und verlinkt auf Teil 2."""
import difflib
import os
import re
from pathlib import Path

import pytest

from conftest import TEIL1, WERKSTATT


@pytest.fixture(params=["chromium", "webkit"])
def seite1(request, pw):
    b = getattr(pw, request.param).launch()
    ctx = b.new_context(viewport={"width": 1024, "height": 800})
    pg = ctx.new_page()
    fehler, extern = [], []
    pg.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: fehler.append(str(e)))
    pg.on("request", lambda r: None if r.url.startswith(("file:", "data:", "about:")) else extern.append(r.url))
    pg.goto(TEIL1.as_uri())
    yield pg
    ctx.close()
    b.close()
    assert not fehler, fehler
    assert not extern, extern


def test_kasten_teil2_und_ruecklink(seite1):
    k = seite1.locator("a.teil2")
    assert k.is_visible()
    assert k.get_attribute("href") == "werkstatt.html"
    assert "Teil 2: Szenen-Werkstatt" in k.inner_text()
    # Der Kasten steht ganz oben, der Check-Kasten bleibt darunter erhalten.
    assert seite1.evaluate("document.getElementById('app').firstElementChild.className") == "teil2"
    assert seite1.locator("section.check #ck").is_visible()
    k.click()
    seite1.wait_for_url("**/werkstatt.html")
    assert seite1.locator("h1").inner_text() == "Szenen-Werkstatt"
    seite1.click("a.zu1")
    seite1.wait_for_url("**/index.html")
    assert seite1.locator("a.teil2").is_visible()


def test_teil1_uebungsrunde(seite1):
    seite1.locator("[data-p]").first.click()
    for _ in range(40):
        if seite1.locator(".big").count():
            break
        if seite1.locator("#pr").count():  # Reihenfolge-Aufgabe
            n = seite1.locator(".opts .opt").count()
            for j in range(n):
                seite1.click(f'.opts .opt[data-j="{j}"]')
            seite1.click("#pr")
        else:
            seite1.click('.opts .opt[data-j="0"]')
        assert seite1.locator(".fb.ok").is_visible()
        seite1.click("#nx")
    big = seite1.locator(".big").inner_text()
    a, b = big.split(" / ")
    assert a == b and int(a) > 0


def test_teil1_nur_kasten_geaendert():
    """Im Vergleich zum Ausgangsstand kommen nur die CSS-Regel und der Link dazu."""
    pfad = os.environ.get("TEIL1_AUSGANGSSTAND")  # z. B. mit git show <commit>:index.html erzeugt
    if not pfad or not Path(pfad).exists():
        pytest.skip("Ausgangsstand von Teil 1 nicht angegeben (TEIL1_AUSGANGSSTAND)")
    alt = Path(pfad).read_text(encoding="utf-8").split("\n")
    neu = TEIL1.read_text(encoding="utf-8").split("\n")
    diff = list(difflib.ndiff(alt, neu))
    weg = [l[2:] for l in diff if l.startswith("- ")]
    dazu = [l[2:] for l in diff if l.startswith("+ ")]
    assert len(weg) == 1 and len(dazu) == 2, (weg, dazu)
    assert dazu[0].startswith(".teil2{")
    # Die geänderte Zeile ist bis auf den eingefügten Link gleich geblieben.
    link = re.search(r'<a class="teil2" href="werkstatt.html">.*?</a>', dazu[1]).group(0)
    assert dazu[1].replace(link, "", 1) == weg[0]


def test_werkstatt_link_zurueck():
    html = WERKSTATT.read_text(encoding="utf-8")
    assert 'href="index.html"' in html
