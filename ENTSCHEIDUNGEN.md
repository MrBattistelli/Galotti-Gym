# Entscheidungen

Jede Entscheidung mit kurzer Begründung, in der Reihenfolge, in der sie gefallen ist.

## Arbeitsumgebung

1. **Repository als ZIP-Archiv geladen.** Auf dem Rechner gab es weder eine lokale Kopie noch Git oder Node.js. Das öffentliche Repository wurde deshalb als ZIP von GitHub geladen, `index.html` und `README.md` dienen als Ausgangsstand.
2. **Tests mit Playwright für Python statt Node.** Node.js ist nicht installiert, Python 3.12 schon. Playwright für Python mit pytest kann dieselben Browser steuern (Chromium und WebKit) und läuft ohne weitere Werkzeuge.
3. **Kein Git, daher kein Commit und kein Push aus dieser Sitzung.** Das Herunterladen einer portablen Git-Version wurde von der Rechteprüfung dieser Sitzung abgelehnt. Alle Dateien liegen fertig im Arbeitsordner, die geplanten Commits stehen am Ende dieser Datei. Der Push auf `main` muss von Hand erfolgen (siehe README, Abschnitt „Veröffentlichen“).

## Originaltext

4. **Hauptquelle Wikisource (Erstausgabe Berlin 1772).** Die Transkription ist gemeinfrei, als „fertig“ markiert und zweimal am Scan Korrektur gelesen. Sie gibt den Originaltext von 1772 wieder, der auch der Uraufführung zugrunde liegt.
5. **Zweite Quelle zeno.org (Hanser-Ausgabe, hg. von Herbert G. Göpfert).** Das Deutsche Textarchiv hätte dieselbe Erstausgabe, verlangt beim Abruf aber eine Browserprüfung, die ein automatischer Abruf nicht umgehen soll. Projekt Gutenberg (gutenberg.org) antwortete mit Fehler 503, projekt-gutenberg.org brach die Verbindung ab. zeno.org folgt einer späteren, behutsam modernisierten Textfassung, deshalb gibt es dort viele Schreibungsunterschiede (bey/bei, seyn/sein). Alle Abweichungen stehen in `QUELLEN.md`.
6. **Schreibung der Erstausgabe bleibt unverändert,** auch „zuwissen“ (II,4), „Gräfinn“ und „Ueberlegung“. So verlangt es der Auftrag, und die Schülerinnen und Schüler sehen den Originaltext.
7. **Gedankenstriche im Szenentext bleiben.** Die Regel „Kommas statt Gedankenstrichen“ gilt für eigene Texte. Lessings Striche sind Teil des Originals und für die Analyse wichtig (Abbrüche, Pausen). In Zitaten innerhalb eigener Texte werden Stellen mit Strichen vermieden oder mit […] gekürzt.

## Zeilen und Belege

8. **Feste Zeilen statt Bildschirmzeilen.** Jede Szene ist in den Daten in Zeilen von höchstens etwa 56 Zeichen gegliedert, ähnlich einer gedruckten Seite. So sind die Zeilennummern auf Handy, iPad und PC gleich. Auf schmalen Bildschirmen bricht eine Zeile innerhalb ihrer Zeile um, die Nummer bleibt in der eigenen Spalte daneben.
9. **Die Personenangabe unter der Szenenüberschrift ist Zeile 1.** Sie ist Nebentext und kann in Belegen vorkommen. Die Überschrift („Vierter Auftritt.“) wird nicht gezählt.
10. **Belegformat wie in Teil 1:** eine Zeile `(II,10, Z. 5)`, zwei Zeilen `(II,10, Z. 5 f.)`, ab drei Zeilen `(II,10, Z. 5-7)` mit Bindestrich, damit kein Gedankenstrich entsteht.
11. **Zeilenangaben werden aus Zitaten berechnet und geprüft.** Jede Stelle in den Daten hat ein wörtliches Zitat. Ein Test prüft, dass das Zitat genau in den angegebenen Zeilen steht. So fällt jede Verschiebung sofort auf.

## Bewertung in den Modulen

12. **Beleg-Detektiv:** Richtig ist eine Auswahl, wenn jede gewählte Zeile zu einer der richtigen Stellen gehört. Es reicht, eine richtige Stelle zu finden. Teilweise richtig ist eine Auswahl, die richtige und falsche Zeilen mischt. Liegt eine falsche Zeile direkt neben einer richtigen Stelle, sagt die Rückmeldung „knapp daneben“.
13. **Phasen gliedern:** Grenzen dürfen auf jede Zeile gesetzt werden. Eine Grenze gilt als getroffen, wenn sie höchstens drei Zeilen von der Grenze im Muster entfernt liegt, weil Phasengrenzen Deutungssache sind. Abweichungen werden als Anlass zum Nachdenken formuliert, nicht als Fehler.
14. **Fehlerjagd:** Der Text ist in kurze Abschnitte geteilt, jeder Abschnitt ist antippbar. Fehler sind nicht kürzer oder länger als andere Abschnitte, damit die Länge nichts verrät. Die Zahl der Fehler wird genannt, das erleichtert die Suche ohne die Lösung zu verraten.
15. **Freitext wird nie automatisch bewertet.** Die App zeigt nur Mustersatz und Checkliste, abgehakt wird selbst.

## Datenschutz und Speicherung

16. **Entwürfe der Freitexte werden im localStorage gespeichert,** damit auf dem iPad nichts verloren geht, wenn Safari einen Tab neu lädt. Sie verlassen das Gerät nie. Für geteilte Geräte gibt es am Ende der Werkstatt und auf der Startseite einen Knopf zum Löschen.
17. **Ein Schlüssel `galottiWerkstatt.v1`,** getrennt vom Schlüssel von Teil 1, damit sich beide Teile nicht stören.

## Teil 1

18. **Der neue Kasten steht ganz oben auf der Startseite von Teil 1.** Er ist ein Link mit großer Fläche im Stil von Teil 1. Sonst bleibt Teil 1 unverändert, auch der vorhandene Check-Kasten auf der Startseite mit seiner bisherigen Überschrift.
19. **Nur eine CSS-Regel und ein Link in Teil 1.** Ein Test vergleicht Teil 1 mit dem Ausgangsstand und erlaubt genau diese zwei Änderungen.

## Tests und Prüfung

20. **Fakten zur Einordnung am Volltext geprüft.** Jede Angabe zur Vorgeschichte (I,1, I,6, II,2, II,6, III,4, IV,2, IV,7) wurde im Text der Erstausgabe nachgelesen, bevor sie in die Daten kam.
21. **Belege in allen Texten werden geprüft, nicht nur in Modul 1.** Ein Test sucht in allen Texten jedes Zitat mit Belegangabe und prüft es gegen den Szenentext. Die absichtlich falschen Belege der Fehlerjagd prüft er umgekehrt: Sie müssen falsch sein.
22. **Browsertests mit eigenen Fixtures statt pytest-playwright.** So genügen zwei Pakete (pytest, playwright), und Chromium, WebKit, iPad und Handy laufen in einem Durchgang.
23. **Ein Fehler beim Testen behoben:** Im Satzbaukasten sammelten sich bei jeder Aufgabe neue Ereignis-Listener. Die Listener hängen jetzt an den Eingabefeldern der jeweiligen Aufgabe.

## Geplante Commits

Da aus dieser Sitzung nicht committet werden konnte, hier die vorgesehene Aufteilung:

1. `Plan und Entscheidungen für Teil 2` (PLAN.md, ENTSCHEIDUNGEN.md)
2. `Szenen-Werkstatt mit Szenentexten und Modulen 1 bis 5` (werkstatt.html, QUELLEN.md)
3. `Tests für Daten, Module und Teil 1` (tests/)
4. `Teil 1: Kasten mit Link zur Szenen-Werkstatt` (index.html)
5. `README, Prüfliste` (README.md, PRUEFLISTE.md)
