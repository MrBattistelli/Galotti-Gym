"""Gemeinsame Hilfen für die Tests der Szenen-Werkstatt.

Ausführen (im Ordner des Repositorys):
    python -m pip install pytest playwright
    python -m playwright install chromium webkit
    python -m pytest tests
"""
import json
import re
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
WERKSTATT = ROOT / "werkstatt.html"
TEIL1 = ROOT / "index.html"
KEY = "galottiWerkstatt.v1"
SZENEN = ["II,4", "II,10", "III,5", "IV,3"]
ASPEKTE = ["absichten", "redestrategien", "beziehung", "charakter", "stand"]

# Belegangabe wie (II,10, Z. 5), (II,10, Z. 5 f.) oder (II,10, Z. 5-7)
REF = re.compile(r"\((II,4|II,10|III,5|IV,3), Z\. (\d+)(?:-(\d+)| (f)\.)?\)")
# Zitat direkt vor einer Belegangabe
QREF = re.compile(r"„([^“]+)“ \((II,4|II,10|III,5|IV,3), Z\. (\d+)(?:-(\d+)| (f)\.)?\)")


def bereich(m, start=2):
    """Zeilenbereich (von, bis) aus einem Treffer von REF oder QREF."""
    a = int(m.group(start + 1))
    if m.group(start + 2):
        b = int(m.group(start + 2))
    elif m.group(start + 3):
        b = a + 1
    else:
        b = a
    return a, b


class Szene:
    """Szenentext so zerlegt, wie die App ihn anzeigt."""

    def __init__(self, sz, d):
        self.sz = sz
        self.sprecher = d["sprecher"]
        self.roh = [l.strip() for l in d["text"].split("\n") if l.strip()]
        self.plain = [self._plain(l) for l in self.roh]

    def _plain(self, l):
        for n in self.sprecher:
            if l.startswith(n + ": "):
                l = l[len(n) + 2:]
                break
        return l.replace("_", "")

    def __len__(self):
        return len(self.roh)

    def text(self, a, b):
        return " ".join(self.plain[a - 1:b])

    def steht_in(self, zitat, a, b):
        """Steht das Zitat (Teile mit […] getrennt) vollständig in den Zeilen a bis b?"""
        if a < 1 or b > len(self) or a > b:
            return False
        t = self.text(a, b)
        teile = [p.strip() for p in re.split(r"\s*\[…\]\s*", zitat) if p.strip()]
        pos = 0
        for p in teile:
            i = t.find(p, pos)
            if i < 0:
                return False
            pos = i + len(p)
        return True

    def startzeilen(self, zitat):
        """Alle Zeilen, in denen ein Vorkommen des Zitats beginnt (für Phasenanker)."""
        t, starts = "", []
        for l in self.plain:
            starts.append(len(t))
            t += l + " "
        res, i = [], t.find(zitat)
        while i >= 0:
            res.append(max(n + 1 for n, s in enumerate(starts) if s <= i))
            i = t.find(zitat, i + 1)
        return res


@pytest.fixture(scope="session")
def pw():
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def daten(pw):
    b = pw.chromium.launch()
    pg = b.new_page()
    pg.goto(WERKSTATT.as_uri())
    d = json.loads(pg.evaluate("JSON.stringify(DATEN)"))
    b.close()
    return d


@pytest.fixture(scope="session")
def szenen(daten):
    return {sz: Szene(sz, d) for sz, d in daten["szenen"].items()}


def alle_texte(obj, pfad=()):
    """Alle Zeichenketten in DATEN mit ihrem Pfad, ohne die Szenentexte."""
    if isinstance(obj, str):
        yield pfad, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if len(pfad) == 2 and pfad[0] == "szenen" and k == "text":
                continue
            yield from alle_texte(v, pfad + (k,))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from alle_texte(v, pfad + (i,))
