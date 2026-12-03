# Galotti-Gym

Training zu Lessings Emilia Galotti für die Dramenszeneninterpretation.

* **Teil 1** (`index.html`): Wissen trainieren, mit Übungsrunden und Karteikarten.
* **Teil 2: Szenen-Werkstatt** (`werkstatt.html`): Szenen selbstständig interpretieren. Auf der Startseite von Teil 1 führt ein Kasten dorthin, die Werkstatt verlinkt zurück.

Beide Teile sind einzelne HTML-Dateien ohne Verbindungen nach außen. Sie laufen auf GitHub Pages, auf iPads, Tablets, Handys und PCs, auch ohne Internet, wenn die Datei lokal geöffnet wird.

## Teil 2 für Lehrkräfte

### Aufbau

Die Werkstatt arbeitet mit vier Szenen: II,4 (Odoardo und Claudia), II,10 (Marinelli und Appiani), III,5 (Der Prinz und Emilia) und IV,3 (Orsina und Marinelli). Der Text folgt wörtlich der Erstausgabe von 1772 (Quellen in `QUELLEN.md`). Die Grundlage sind die fünf Analyseaspekte aus Teil 1: Absichten, Redestrategien, Beziehung, Charakter/Haltungen, Repräsentation des Standes.

| Modul | Inhalt | Zeit |
| --- | --- | --- |
| 1 Beleg-Detektiv | Zu einer Behauptung die belegenden Zeilen im Szenentext antippen. Rückmeldung mit richtiger Stelle und Erklärung, falsche Aufgaben werden am Ende wiederholt. | etwa 10 Minuten je Szene |
| 2 Satzbaukasten | Analysesätze aus Beobachtung, Beleg und Deutung zusammensetzen, typische Fehler erkennen, fertige Sätze einem Aspekt zuordnen. | etwa 10 Minuten je Szene |
| 3 Deutungshypothese | Die beste von vier Hypothesen wählen. Danach wird jede Hypothese erklärt (zu allgemein, nur inhaltlich, nicht belegbar, zu eng). | etwa 5 Minuten je Szene |
| 4 Fehlerjagd | In einem Beispieltext (Einleitung oder Analyseabsatz) Fehler antippen und die Fehlerart wählen. Danach die korrigierte Fassung lesen. | etwa 10 Minuten je Text |
| 5 Szenen-Werkstatt | In fünf Schritten: Einordnung, Phasen gliedern, drei Aspekte wählen, eigene Analysesätze schreiben, Selbstabgleich mit Mustersatz und Checkliste. Kopieren oder Druckansicht am Ende. | etwa 30 bis 45 Minuten je Szene |

### Empfohlene Reihenfolge

Die Module bauen aufeinander auf: erst lesen, dann Belege finden (1), Sätze bauen (2), Hypothesen bewerten (3), Fehler erkennen (4) und zuletzt selbst schreiben (5). Sinnvoll ist, eine Szene erst über „Szenen lesen“ zu lesen und sie dann durch die Module 1 bis 5 zu begleiten. Modul 5 eignet sich auch als Hausaufgabe, die Sätze lassen sich kopieren oder drucken.

### Zeilennummern

Die App nummeriert die Zeilen selbst. **Die Zeilennummern gelten nur für diese App, in der Reclam-Ausgabe weichen sie ab.** Die App zeigt diesen Hinweis bei jeder Szene. Belege im Format `(II,10, Z. 12 f.)` beziehen sich immer auf die App.

### Bewertung

Module 1 bis 4 geben sofort Rückmeldung. Freie Texte in Modul 5 werden **nie automatisch bewertet**: Die Schülerinnen und Schüler vergleichen ihre Sätze mit einem Mustersatz („eine mögliche Deutung“) und haken eine Checkliste selbst ab.

### Datenschutz

* Kein Konto, keine Namen, kein Login.
* Fortschritt und eigene Sätze werden nur im Browser des Geräts gespeichert (localStorage, Schlüssel `galottiWerkstatt.v1`). Es wird nichts gesendet, die Seite lädt nichts von anderen Servern.
* Auf geteilten Geräten am Ende „Fortschritt und Texte löschen“ (Startseite) oder „Meine Texte zu … löschen“ (Modul 5) antippen.

### Inhalte anpassen

Alle Inhalte stehen im Objekt `DATEN` am Anfang des ersten Skripts in `werkstatt.html`. Am Programm darunter muss nichts geändert werden.

* **Szenentexte** (`szenen`): Jede Zeile im Text ist eine nummerierte Zeile. `Name: ` am Zeilenanfang beginnt eine Replik, `_Text_` ist Nebentext (kursiv).
* **Beleg-Detektiv** (`belegDetektiv`): Behauptung, Aspekt, richtige Stellen mit `von`, `bis` und wörtlichem `zitat`, Erklärung.
* **Satzbaukasten** (`satzbaukasten`): genau eine Option je Baustein mit `richtig: true`, die anderen mit `fehler` und `erklaerung`.
* **Hypothesen** (`hypothesen`): genau eine mit `beste: true`.
* **Fehlerjagd** (`fehlerjagd`): Abschnitte als Text oder als Fehler `{ falsch, richtig, typ, erklaerung }`.
* **Werkstatt** (`werkstatt`): Einordnungsbausteine, Musterphasen (`anker` ist ein Zitat aus der ersten Zeile der Phase), Mustersätze je Aspekt.

Wer Zeilen im Szenentext einfügt oder löscht, verschiebt alle Nummern. Danach unbedingt die Tests laufen lassen: Sie melden jede Zeilenangabe und jedes Zitat, das nicht mehr passt.

### Tests

Benötigt Python 3 (einmalig einrichten):

```
python -m pip install pytest playwright
python -m playwright install chromium webkit
python -m pytest tests
```

* `tests/test_daten.py` prüft jede Zeilenangabe und jedes Zitat gegen den Szenentext, je Aufgabe genau eine richtige Lösung, Mindestumfang, Wortzahl der Fehlerjagd, verbotene Inhalte und Schreibregeln.
* `tests/test_e2e.py` spielt jedes Modul mit richtigen und falschen Antworten in Chromium, WebKit und auf einem iPad durch, dazu Handy-Lesbarkeit, Tastatur, hell und dunkel, Speicherung und Druckansicht.
* `tests/test_teil1.py` prüft, dass Teil 1 weiter funktioniert und auf Teil 2 verlinkt.

### Weitere Dokumente

* `PRUEFLISTE.md`: Stellen, die eine fachliche Durchsicht verdienen.
* `QUELLEN.md`: Textquellen, Abrufdatum, Abweichungen zwischen den Ausgaben.
* `PLAN.md` und `ENTSCHEIDUNGEN.md`: Planung und begründete Entscheidungen.

## Veröffentlichen

GitHub Pages liefert den Stand des Branches `main` aus. Neue oder geänderte Dateien hochladen und auf `main` committen, zum Beispiel über „Add file“, „Upload files“ auf github.com oder mit Git:

```
git add index.html werkstatt.html README.md PLAN.md ENTSCHEIDUNGEN.md QUELLEN.md PRUEFLISTE.md tests
git commit -m "Teil 2: Szenen-Werkstatt"
git push origin main
```
