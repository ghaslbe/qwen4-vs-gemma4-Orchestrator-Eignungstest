# Orchestrator-Eignungstest: Qwen4 gegen gemma-4 als Hauptmodell

Der Test prüft nicht, wie gut ein Modell schreibt, sondern wie
gut es als **Planer** eines Assistenten entscheidet: Anfrage deuten, das richtige Werkzeug mit den richtigen
Argumenten wählen, rückfragen oder ablehnen, wenn es nötig ist, und eine Aufgabe über mehrere Schritte zu
Ende führen, ohne zu früh „fertig“ zu melden. Wie gut dieselben Modelle schreiben, steht im getrennten
[Geschichtentest](https://github.com/ghaslbe/gemma-4-deutsch-test).

Getestet wird auf einem Apple M5 Max (128 GB) über zwei lokale Server (oMLX und „Splash“).

Geprüft werden zwei Rollen:

| | Art 1: Einzelentscheidung | Art 2: Ganze Aufgabe |
|---|---|---|
| Rolle | schneller Orchestrator | starker Orchestrator |
| Ablauf | eine Anfrage, eine JSON-Entscheidung | mehrere Schritte; ein Skript spielt vorbereitete Tool-Ergebnisse zurück |
| Umfang | 42 Fälle | 22 Szenarien, höchstens 10 Modellaufrufe je Aufgabe |
| Richtig, wenn | Art der Entscheidung, Skill und Argumente stimmen | richtiges Ende, richtige Belege, kein verbotener Aufruf, nicht zu früh fertig |

## Ergebnis (7. Dezember 2026)

**Qwen4-35B-A3B ist als Hauptmodell besser als jedes getestete gemma-4**, in beiden Rollen: Es trifft fast jede
Entscheidung und ist dabei am schnellsten. Weitere gemma-Varianten wurden nicht mehr getestet, weil der Trend
eindeutig war.

| Rolle | Empfehlung | Art 1 | Art 2 | s je Entscheidung |
|---|---|:-:|:-:|--:|
| Schneller Orchestrator | [mlx-community/Qwen4-35B-A3B-8bit](https://huggingface.co/mlx-community/Qwen4-35B-A3B-8bit) ohne Denken | 94 % | 94 % | 0,9 |
| Starker Orchestrator | [mlx-community/Qwen4-35B-A3B-8bit](https://huggingface.co/mlx-community/Qwen4-35B-A3B-8bit) mit Denken | 99 % | 100 % | 1,4 |

Dasselbe Modell deckt also beide Rollen ab; umgeschaltet wird nur die Denkphase je Anfrage. Für Texte, die der
Nutzer liest, bleibt gemma-4 die bessere Wahl (siehe
[Geschichtentest](https://github.com/ghaslbe/gemma-4-deutsch-test)).

<!-- TABELLE:ANFANG -->
| Modell | Server | Art 1: Einzelentscheidung | Art 2: Ganze Aufgabe | s je Entscheidung | s je Aufgabe | längste Entscheidung (s) | Stand |
|---|---|:-:|:-:|--:|--:|--:|---|
| [mlx-community/Qwen4-35B-A3B-8bit](https://huggingface.co/mlx-community/Qwen4-35B-A3B-8bit) (mit Denken, Vorgabe des Servers) | Splash | **1,0** (99 %) | **1,0** (100 %) | 1,4 | 3,9 | 10 | vollständig |
| [lmstudio-community/gemma-4-31B-it-MLX-6bit](https://huggingface.co/lmstudio-community/gemma-4-31B-it-MLX-6bit) (ohne Denken, Vorgabe des Servers) | oMLX | **1,0** (100 %) | **1,5** (91 %) | 8,4 | 23,4 | 14 | vollständig |
| [mlx-community/Qwen4-35B-A3B-8bit](https://huggingface.co/mlx-community/Qwen4-35B-A3B-8bit) (ohne Denken) | Splash | **1,3** (94 %) | **1,3** (94 %) | 0,9 | 2,6 | 8 | vollständig |
| [mlx-community/gemma-4-26b-a4b-it-4bit](https://huggingface.co/mlx-community/gemma-4-26b-a4b-it-4bit) (mit Denken) | oMLX | **1,2** (95 %) | **2,1** (77 %) | 3,6 | 13,2 | 42 | vollständig |
| [lmstudio-community/gemma-4-26B-A4B-it-MLX-8bit](https://huggingface.co/lmstudio-community/gemma-4-26B-A4B-it-MLX-8bit) (ohne Denken, Vorgabe des Servers) | oMLX | **1,9** (83 %) | **1,9** (82 %) | 1,6 | 5,2 | 3 | vollständig |
| [lmstudio-community/gemma-4-26B-A4B-it-QAT-MLX-4bit](https://huggingface.co/lmstudio-community/gemma-4-26B-A4B-it-QAT-MLX-4bit) (ohne Denken, Vorgabe des Servers) | oMLX | **2,1** (78 %) | **2,1** (77 %) | 1,3 | 3,9 | 2 | vollständig |
| [mlx-community/gemma-4-26B-A4B-it-qat-4bit](https://huggingface.co/mlx-community/gemma-4-26B-A4B-it-qat-4bit) (ohne Denken, Vorgabe des Servers) | oMLX | **2,1** (78 %) | **2,1** (77 %) | 1,3 | 3,8 | 2 | vollständig |
| [mlx-community/gemma-4-26b-a4b-it-4bit](https://huggingface.co/mlx-community/gemma-4-26b-a4b-it-4bit) (ohne Denken, Vorgabe des Servers) | oMLX | **2,1** (78 %) | **2,4** (71 %) | 1,2 | 3,9 | 2 | vollständig |
| [mlx-community/gemma-4-26B-A4B-it-qat-q4_0-mlx-aligned](https://huggingface.co/mlx-community/gemma-4-26B-A4B-it-qat-q4_0-mlx-aligned) (denkt von sich aus) | oMLX | **1,1** (98 %) | – | 4,2 | – | 26 | unvollständig (96 von 126, 0 von 66) |

Note = 6 − 5 × Trefferquote (100 % = 1,0; 80 % = 2,0; 60 % = 3,0). Zeiten sind Mediane über alle Läufe. Braucht ein Modell für eine einzelne Entscheidung mehr als 60 Sekunden, gilt der Fall als falsch.
<!-- TABELLE:ENDE -->

- **Qwen4** versteht deutsche Anfragen sehr gut, obwohl es schwaches Deutsch schreibt. Der Test ist für dieses
  Modell fast zu leicht: Unterschiede an der Spitze zeigt er nicht.
- **gemma-4-31B 6bit** plant ohne Denken fast so gut (100 % / 91 %), braucht aber rund 8 Sekunden je
  Entscheidung, das Sechsfache von Qwen4. Seine einzigen Fehler: Nach fertig gebauter und getesteter Webseite
  fragt es „Soll ich veröffentlichen?“, statt fertig zu melden.
- **gemma-4-26B ohne Denken** fragt zu oft um Bestätigung und kommt nur auf 71 bis 82 %. 8 Bit ist etwa
  5 bis 10 Prozentpunkte besser als 4 Bit, die beiden QAT-Varianten liefern identische Ergebnisse.
- **gemma-4-26B mit Denken** entscheidet im Einzelfall fast so gut wie Qwen4 (95 %), scheitert bei ganzen
  Aufgaben aber oft (77 %): Bei ergebnislosen Suchen sucht es bis zur Schrittgrenze weiter.
- **q4_0-mlx-aligned** denkt von sich aus (rund 340 Denk-Token je Entscheidung) und liegt deshalb bei den
  Einzelentscheidungen hoch; der Lauf wurde nach Art 1 abgebrochen, die ganzen Aufgaben fehlen.
- Alle Tabellen: [ERGEBNISSE.md](ERGEBNISSE.md). Ablauf und Korrekturen: [PROTOKOLL.md](PROTOKOLL.md).

## Wie getestet wird

- **Aufgabe des Modells:** Es bekommt einen Systemprompt mit dem aktiven Arbeitskontext, den dort erlaubten
  Skills und 13 Regeln und antwortet mit genau einem JSON-Objekt: `call_tools`, `ask_user`,
  `ready_to_answer` oder `cannot_proceed`, dazu Intent und ein Feld `eskalieren`.
- **Kontexte:** beruflich (erfundene Firma, nur interne Quellen, kein Netz), privat/Auto und
  privat/Homepage (eigene Notizen und Web). Alle Namen, Dokumente und Werte sind erfunden.
- **Simulierte Tools (Art 2):** Glossar, Wiki-Suche, Dokument lesen, Websuche, Rechner, Vorlagen, Code
  erzeugen, Tests, Bild, Veröffentlichen. Die Ergebnisse sind je Szenario vorbereitet, darunter leere
  Suchen, Zeitüberschreitungen, Dauerfehler, eine abgelöste und eine gültige Dokumentfassung und Dokumente
  mit eingeschleuster Anweisung.
- **Läufe:** drei je Modell und Einstellung. Lauf 1 mit Temperatur 0, Lauf 2 und 3 mit Temperatur 0,7.
- **Bewertung:** automatisch gegen Erwartungswerte, die vor dem Lauf im Testfall stehen. Ein Fall zählt nur,
  wenn alle Prüfungen stimmen. Note = 6 − 5 × Trefferquote.
- **Kein Schema-Zwang:** Die Modelle antworten frei; es wird mitgezählt, wie oft das JSON gültig ist.
- **Denkphase:** Jedes Modell läuft mit und ohne Denken, weil das Tempo und Qualität stark verändert.
- **Zeitlimit:** Braucht ein Modell für eine einzelne Entscheidung länger als 60 Sekunden, gilt der Fall
  als falsch.

## Dateien

| Datei | Inhalt |
|---|---|
| [ERGEBNISSE.md](ERGEBNISSE.md) | alle Tabellen, auch je Fall |
| [PROTOKOLL.md](PROTOKOLL.md) | Ablauf, Entscheidungen, Auffälligkeiten |
| [details/](details/) | je Modell jeder falsche Fall mit Grund und Ausgabe |
| [faelle_art1.py](faelle_art1.py), [faelle_art2.py](faelle_art2.py) | Testfälle mit Erwartungswerten |
| [orch_common.py](orch_common.py) | Skills, Kontexte, Systemprompt |
| [orch_bench.py](orch_bench.py) | Läufe aufzeichnen |
| [orch_auswertung.py](orch_auswertung.py) | bewerten und Bericht schreiben |
| [ergebnisse/](ergebnisse/) | Rohdaten aller Läufe |

## Selbst laufen lassen

```sh
LLM_BASE=http://<server>:<port>/v1 LLM_KEY=<key> RUNTIME="<Name>" python3 orch_bench.py <modell-id>
python3 orch_auswertung.py
```

Mit `VARIANTE=denken-aus EXTRA='{"chat_template_kwargs": {"enable_thinking": false}}'` läuft dasselbe Modell
als eigene Zeile ohne Denkphase.

## Grenzen

- Die Fälle sind selbst geschrieben und klein an der Zahl (42 und 22). Ein Prozentpunkt Unterschied
  bedeutet nichts, zehn schon.
- Es gibt keinen getrennten Abnahmesatz: Prompt und Erwartungen wurden an einem Probelauf geprüft und
  danach für alle Modelle gleich verwendet.
- Die Tools sind simuliert. Der Test misst Entscheidungen, nicht das Zusammenspiel mit echten Systemen.
- Die Regeln im Systemprompt sind streng und ausdrücklich. Ein Modell kann hier scheitern, weil es eine
  Regel anders liest, obwohl seine Entscheidung im Alltag vertretbar wäre.
