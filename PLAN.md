# Plan: Galotti-Gym, Teil 2 „Szenen-Werkstatt“

## Ziel

Teil 1 trainiert Wissen, Teil 2 trainiert die Anwendung: Die Schülerinnen und Schüler lesen eine Dramenszene genau, belegen Beobachtungen, deuten sie und verbinden alles zu einer gegliederten Interpretation. Grundlage sind die fünf Analyseaspekte aus Teil 1: Absichten, Redestrategien, Beziehung, Charakter/Haltungen, Repräsentation des Standes.

## Dateien

| Datei | Inhalt |
| --- | --- |
| `werkstatt.html` | Teil 2, eine Datei mit CSS, JavaScript und allen Daten |
| `index.html` | Teil 1, nur ergänzt um den Kasten „Teil 2: Szenen-Werkstatt“ |
| `tests/` | Datentests und Playwright-Tests (Python, pytest) |
| `PLAN.md`, `ENTSCHEIDUNGEN.md`, `QUELLEN.md`, `PRUEFLISTE.md`, `README.md` | Dokumentation |

## Szenen

Nur diese vier Szenen, Text wörtlich aus Wikisource (Erstausgabe Berlin 1772), abgeglichen mit zeno.org (Hanser-Ausgabe):

| Szene | Figuren | Schwerpunkt |
| --- | --- | --- |
| II,4 | Odoardo und Claudia (Pirro) | Streit um Stadt, Hof und Erziehung, Odoardos Misstrauen gegen den Prinzen |
| II,10 | Marinelli und Appiani | Marinellis Gesandtschaftsplan, Appianis Weigerung, Beleidigung und Duellforderung |
| III,5 | Der Prinz und Emilia (Marinelli) | Der Prinz nimmt Emilia nach dem Überfall „in Schutz“, Marinellis Monolog |
| IV,3 | Orsina und Marinelli | Orsina durchschaut die Lage, Spott über Marinelli, „Zufall“ als Gotteslästerung |

## Datenstruktur

Am Anfang des Skripts steht ein Objekt `DATEN`, gegliedert und kommentiert:

* `szenen`: je Szene Titel, Kurzbeschreibung und Text als Zeilenblock. Jede Zeile des Blocks ist eine nummerierte Zeile. `Name: ` am Zeilenanfang beginnt eine Replik, `_…_` ist Nebentext (kursiv).
* `aspekte`: die fünf Analyseaspekte mit Leitfrage.
* `belegDetektiv`: Behauptungen mit Aspekt, richtigen Stellen (`von`, `bis`, `zitat`) und Erklärung.
* `satzbaukasten`: Satzaufgaben (Beobachtung, Beleg, Deutung mit je 3 bis 4 Optionen und Fehlererklärungen) und Aspektaufgaben.
* `hypothesen`: je Szene 4 Deutungshypothesen, eine davon die beste, alle mit Schwächenerklärung.
* `fehlerjagd`: Beispieltexte als Abschnitte, fehlerhafte Abschnitte mit Fehlerart, Korrektur und Erklärung.
* `werkstatt`: je Szene Bausteine zur Einordnung, Musterphasen, Hinweise und Mustersätze zu allen fünf Aspekten.

## Module

1. **Beleg-Detektiv**: Szene wählen, Behauptung lesen, Zeilen antippen, prüfen. Mindestens 6 Behauptungen je Szene, alle fünf Aspekte je Szene vertreten. Mehrere richtige Stellen möglich: richtig ist, wer nur Zeilen aus den richtigen Stellen wählt.
2. **Satzbaukasten**: je Szene 3 Satzaufgaben (drei Bausteine, je 3 bis 4 Optionen mit typischen Fehlern) und 2 Aspektaufgaben.
3. **Deutungshypothese wählen**: je Szene 4 Hypothesen (beste, zu allgemein, nur inhaltlich, nicht belegbar oder zu eng), danach Erklärung zu allen.
4. **Fehlerjagd**: je Szene ein Beispieltext (120 bis 200 Wörter) mit 4 bis 6 Fehlern. Stellen antippen, Fehlerart zuordnen, prüfen, korrigierte Fassung lesen.
5. **Szenen-Werkstatt**: geführt in fünf Schritten (Einordnung, Phasen, drei Aspekte wählen, eigene Sätze, Selbstabgleich mit Mustersatz und Checkliste), danach Kopieren oder Druckansicht.

## Technik und Gestaltung

* Gleiche Content-Security-Policy wie Teil 1, keine externen Ressourcen, Systemschriften, eigene SVG-Grafik.
* Gestaltung, Farben und Bedienlogik wie Teil 1 (helles und dunkles Schema, große Schaltflächen, sichtbarer Fokus, reduzierte Bewegung).
* Szenentext mindestens 17px, Zeilennummern in eigener Spalte, lange Zeilen brechen mit hängendem Einzug um.
* Speicherung nur in `localStorage` unter `galottiWerkstatt.v1`, alle Zugriffe in try/catch.

## Tests

* **Datentests** (`tests/test_daten.py`): jede Zeilenangabe existiert, jedes Zitat steht in den angegebenen Zeilen, jede Belegangabe der Form `(II,10, Z. 5 f.)` in allen Texten passt zum Zitat davor, genau eine richtige Lösung je Aufgabe, Mindestanzahlen, Wortzahl und Fehlerzahl der Fehlerjagd, verbotene Wörter und Szenen, keine Gedankenstriche in eigenen Texten.
* **Playwright** (`tests/test_e2e.py`): jedes Modul mit richtigen und falschen Antworten in Chromium, WebKit und WebKit mit iPad-Viewport, dazu Handy-Lesbarkeit, Tastaturbedienung, Speicherung, keine Konsolenfehler, keine Netzwerkanfragen nach außen.
* **Teil 1** (`tests/test_teil1.py`): Startseite, Link zu Teil 2, eine Übungsrunde, keine Konsolenfehler.

## Arbeitsschritte

1. Teil 1 lesen, Szenentexte laden und abgleichen.
2. `werkstatt.html` mit Grundgerüst, Datenobjekt und Modul 1, testen.
3. Modul 2, testen.
4. Modul 3, testen.
5. Modul 4, testen.
6. Modul 5 mit Druckansicht, testen.
7. Kasten in Teil 1, Tests für Teil 1.
8. README, QUELLEN, PRUEFLISTE, Rechtschreibprüfung, letzter Testlauf, Commit und Push.
