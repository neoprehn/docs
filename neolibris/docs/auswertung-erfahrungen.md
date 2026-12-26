# Auswertung der Erfahrungen (Schritt 1.10)

**Stand:** 26.12.2026
**Quelle:** [Erfahrungsprotokoll](erfahrungen.md), Schritte 1.0a bis 1.9 im IAM-Pilot
**Zweck:** Aus den Einträgen „Was ein Nutzer selbst entscheiden muss“, „Was automatisch laufen kann“, „Finale Parameter“ und „Probleme“ entstehen Eingabemasken, Steuerknöpfe, Standardwerte und Prüfungen für eine spätere Oberfläche (Ergänzung 01, Teil B). Das [Runbook](runbook-weiterer-rechner-und-thema.md) und die Vorlagen `topics/_vorlage.yaml` und `ontology/_vorlage.yaml` sind die Handarbeitsfassung davon.

## 1. Was ein Nutzer entscheiden muss (Eingabemasken)

Nach Reihenfolge im Ablauf. „Je Rechner“ gilt einmal je Rechner, „je Thema“ bei jedem neuen Thema.

| Maske | Eingabe | Gilt | Quelle (Schritt) |
|---|---|---|---|
| Rahmen | Literaturordner und Unterordner (`library.include`), Sprache, Dateitypen (Office, Excel), Datenschutz und Nutzungsrechte | je Thema | 1.0, 1.6 |
| Rechner | `LIBRARY_ROOT`, API-Schlüssel, GPU ja/nein, Tesseract und Sprachdaten | je Rechner | 1.0, 1.0a, 1.6-OCR |
| Einlesen | Gescannte Seiten per OCR lesen oder überspringen, Sprachen, Abbildungen auswerten (Modell, Kostengrenze) | je Thema | 1.2, 1.6c |
| Thema | Name, Beschreibung (zweisprachig), 10 bis 20 Suchanfragen, Abgrenzung mit Gegenbeispielen, je Urteil ein Beispiel | je Thema | 1.7 |
| Scout | Stichprobe beurteilen (mindestens 30 je Runde, gesamt etwa 50 `ja`/`grenz`/`nein`), Prompt abnehmen, ob `grenz` mit in die Extraktion geht | je Thema | 1.6b, 1.7 |
| Ontologie | Kern oder Sicherheitsmodul erben; Kompetenzfragen, Begriffsliste, Typen, Beziehungen, Grenzfälle; Freigabe | je Thema | 1.6a, v0.3 |
| Probeextraktion | Ein typisches Kapitel wählen, Sichtung abnehmen, Ontologie-Vorschläge entscheiden | je Thema | 1.8 |
| Zusammenführung | Unsichere Paare entscheiden; ob Stufen und Unterbegriffe getrennt bleiben (Voreinstellung ja) | je Thema | 1.9 |
| Massenlauf | Budget je Lauf, Prüfer-Anbieter, Stichprobenanteil, Wartezeit gegen Preis (Batch), Freigabe nach `--dry-run` | je Thema | 1.8, 1.9 |
| Veröffentlichung | Welche Dokumente öffentlich sein dürfen; Ablauf des Tokens | je Repository | 1.5 |

Befund: Die Entscheidungen konzentrieren sich auf **Abgrenzung und Ontologie**. Alle anderen Eingaben sind Zahlen, Ordner oder Schlüssel. Beide verlangen Fachwissen, deshalb sind sie nicht automatisierbar.

## 2. Was automatisch laufen kann (Steuerknöpfe)

| Knopf | Befehl | Fortsetzbar | Rücknahme |
|---|---|---|---|
| Dienste starten, Datenbank anlegen | `docker compose up -d`, `kg init` | ja | – |
| Einlesen (Text, OCR, Chunks) | `kg ingest [--dry-run]` | ja (Hash) | Dokument-ID bleibt |
| Abbildungen beschreiben | `kg figures [--dry-run]` | ja | `--force` neu |
| Einbetten | `kg embed` | ja | – |
| Scout (Vorfilter, Beurteilung) | `kg scout --topic <id> [--calibrate\|--label\|--train\|--dry-run]` | ja | Zuordnungen `confirmed: false` |
| Extraktion mit Prüfer | `kg extract --topic <id> [--batch] [--dry-run]` | ja | `--undo <run_id>` |
| Zusammenführung | `kg resolve`, `resolve-judge`, `resolve-apply` | ja | `--undo <run_id>` |
| Sicherung | `kg backup`, `kg restore` | – | – |
| Suche | `kg search`, MCP-Server (nur lesend) | – | – |

Befund: Jeder Schritt hat eine Kostenvorschau (`--dry-run`) und ist fortsetzbar. Rücknahme gibt es für Extraktion und Zusammenführung, aber nicht für den Scout als Ganzes.

## 3. Finale Parameter (Standardwerte)

Sie stehen in `config.yaml` und gelten als Voreinstellung für ein neues Thema. Die mit * sind zu prüfen und neu zu kalibrieren.

| Bereich | Wert | Bemerkung |
|---|---|---|
| Chunking | 800 Token, 100 Überlappung, mindestens 30 Zeichen | themenneutral |
| Embedding | `bge-m3`, 1.024 Dimensionen, Batch 32 | lokal, Deutsch schwächer als Englisch |
| Scout* | `similarity_out` 0,48, `similarity_in` 1,0, Vorfilter-Wiederfindung 0,95, Haiku 5.5 | Schwellen je Thema neu, Wiederfindung real etwa 74 % |
| Extraktion | Sonnet 5.5, `parallel` 4, `max_output_tokens` 4.000 | Prompt `extract.md` 0.4 |
| Prüfer | OpenAI `gpt-5.5` (anderer Anbieter als der Extraktor), Stichprobe 20 %, Bestehen ab 80 % richtiger Aussagen, eine Neuextraktion | Prompt `review.md` 0.3 |
| Batch | `group_size` 1.000, `poll_s` 30, `cache_ttl` 1h | halber Preis, Wartezeit Minuten bis Stunden |
| Budget* | `max_eur_per_run` in USD je Lauf | IAM: Grenze 250, Bedarf 139 |
| Zusammenführung | Namensähnlichkeit ab 0,85, Zahlenregel, Modell Sonnet 5.5 | nur `same` wird geschrieben |
| Kosten je Chunk | Scout etwa 0,0006 USD je beurteiltem Chunk (19 USD für 33.307), Extraktion mit Prüfung 0,012 USD im Batch | gemessen am IAM-Pilot |

## 4. Wiederkehrende Probleme

| Problem | Wo aufgetreten | Maßnahme (im Code oder im Runbook) |
|---|---|---|
| Der Probelauf trifft nicht den Massenlauf (Vorspann, zu leichte oder zu schwere Kapitel) | 1.8, 1.9 | Probe über zufällige Chunks (`--limit`) statt ein Kapitel; Probekapitel bewusst typisch wählen (Runbook Schritt 7, 9) |
| Das erste Kapitel testet die Ontologie, nicht die Modelle (fehlender Typ `ProcessStep`) | 1.8 | Zwei Probekapitel mit anderem Charakter, Ontologie-Vorschläge vor dem Massenlauf entscheiden (Runbook Schritt 7) |
| Prompt- oder Ontologie-Änderung verändert die Ausbeute messbar (v0.3: etwa 12 % weniger Entitäten, 21 % weniger Beziehungen) | v0.3 | Vergleich mit gleicher Prüfquote (`--review-all`), alte Läufe vorher mit `--undo` zurücknehmen |
| Schätzung der Kosten lag etwa doppelt zu hoch (Ausgabe-Token) | 1.9 | Nach dem ersten Lauf `est_output_tokens` und `est_chars_per_token` an Messwerten kalibrieren |
| Urteile der Fachperson unzuverlässig, wenn die Aufgabe unklar ist (24 von 24 Paaren „gleich“) | 1.9 | Aufgabe mit klarer Frage und Beispielen stellen, Urteile gegenprüfen; Modell bewusst vorsichtig halten |
| Leerer Wert bei `--undo` startete einen normalen Lauf | 1.9 | Ist jetzt ein Fehler; bei allen Pflichtparametern leer ablehnen |
| Lauf auf dem falschen Thema | 1.8 | `--topic` ist Pflicht ohne Voreinstellung |
| Fremde Dateien oder Pfade (OneDrive nur in der Cloud, Ports belegt) | 1.0a, 1.0 | Vorabprüfung Cloud-Dateien, eigene Ports und eigenes Compose-Projekt |
| Einzelne Chunks liefern keine Tool-Antwort (Werkzeug-Ausgaben, Hashes) | 1.9 | Bleiben `scouted`, im Protokoll als Fehler; kein Hindernis (3 von 11.606) |
| Cache im Batch nur 5 Minuten gültig | 1.9 | `llm.cache_ttl: "1h"` |

## 5. Lücken für die Oberfläche und für ein zweites Thema

- **Scout nicht rücknehmbar im Ganzen.** Es gibt `confirmed: false`, aber keinen `--undo` je Lauf. Für die Oberfläche wäre er nötig.
- **Cache-Trefferquote nicht gespeichert.** Der `Run`-Knoten trägt Kosten, aber nicht die Token aus dem Cache.
- **Lesen über `SAME_AS`** in Suche und MCP-Server fehlt noch; verknüpfte Entitäten erscheinen getrennt.
- **`grenz`-Chunks** (im IAM-Pilot 10.053) sind eine offene Entscheidung; die Wiederfindung des Scouts liegt bei rund 74 %.
- **Schwellen je Thema (erledigt am 26.12.2026):** `scout:` in `topics/<id>.yaml` überschreibt `scout:` in `config.yaml` (Schwellen und Vorfilterbereich); Modelle, Preise und Budget bleiben je Rechner. Anlass: Bei Risikomanagement liegt die erste `ja`-Zone bei Score 0,54, bei IAM bei 0,48.
- **Ontologie-Vorschläge** sind ein Textfeld im Protokoll; eine Oberfläche bräuchte eine Liste zum Annehmen oder Ablehnen.
- **Skill:** Aus dem Runbook lässt sich ein Skill ableiten, der die Schritte nacheinander abfragt (die Entscheidungen aus Abschnitt 1 sind die Fragen).

## 6. Abnahme

Gilt als erfüllt, wenn ein zweites Thema allein mit dem Runbook und den Vorlagen gestartet werden kann. Die Vorlagen laden und stimmen in den Feldern mit dem Muster IAM überein (`tests/test_vorlagen.py`). Ein tatsächlicher Probelauf mit einem zweiten Thema steht aus; der Meilenstein „Prozess stabil“ ist damit hergestellt, aber noch nicht an einem fremden Thema bewiesen.
