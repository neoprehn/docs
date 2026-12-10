# Ergänzung 02 – Betrieb auf mehreren Rechnern

**Stand:** 07.12.2026 (Entwurf zur Entscheidung)
**Bezug:** KONZEPT.md Kapitel 12 (Sicherheit und Betrieb) und Kapitel 13 (Ausblick Phase 3); wird erweitert, nicht ersetzt.
**Anlass:** Der Graph soll auf einen weiteren Rechner übertragen werden können, damit dort gearbeitet oder gesucht werden kann. Offen ist, wie beide Stände in Einklang bleiben.

## 1. Kurzfassung

- Übertragen lässt sich der Graph vollständig, ohne Neuaufbau: Datenbank-Sicherung (`dump`) auf dem einen, Einspielen (`load`) auf dem anderen Rechner.
- Ein dauerhafter Abgleich in beide Richtungen ist mit Neo4j Community **nicht** eingebaut. Zwei Rechner, die gleichzeitig schreiben, laufen auseinander.
- **Empfehlung:** *Ein Rechner schreibt, die anderen lesen.* Wechselt die Schreibrolle, wandert ein frischer Dump hinüber („Staffelstab“). Für den Fall, dass zwei Rechner wirklich getrennt Neues erzeugen, gibt es eine zweite Stufe: Änderungen je Lauf als Datei ausleiten und per `MERGE` einspielen. Sie wird erst gebaut, wenn der Bedarf besteht.
- Vor jeder größeren Änderung am Graphen (zum Beispiel der Extraktion in Schritt 1.8/1.9) braucht es ohnehin eine Sicherung. Die Befehle dafür dienen zugleich der Übertragung.

## 2. Ausgangslage

| Was | Wo es liegt | Wandert mit dem Dump? |
|---|---|---|
| Dokumente, Chunks, Embeddings, Abbildungsbeschreibungen | Neo4j (Docker-Volume `neolibris_neo4j_data`) | ja |
| Themen, Zuordnungen (`TAGGED`), Arbeitsliste (`WorkItem`), Läufe (`Run`) | Neo4j | ja |
| Entitäten und Beziehungen (ab Schritt 1.8) | Neo4j | ja |
| Embedding-Modell `bge-m3` | Docker-Volume `neolibris_ollama_models` | nein, per `ollama pull` |
| Code, Prompts, Ontologie, Themen, `config.yaml` | Git (`neoprehn/neolibris`) | nein, per `git clone` |
| API-Schlüssel, Passwörter | `.env`, nicht im Git | nein, je Rechner eigene Datei |
| Literatur (PDF, Word, PowerPoint) | `LIBRARY_ROOT`, OneDrive | nein, liegt über OneDrive auf beiden Rechnern |
| Vorfilter-Modell, Urteile, Stichproben, Protokolle | `reports/`, nicht im Git | nein, von Hand kopieren |
| OCR-Sprachdaten | `.tessdata/`, Tesseract | nein, je Rechner einrichten |

Zwei Eigenschaften des Datenmodells machen die Übertragung einfach:

- `doc_id` ist der SHA-256 des Dateiinhalts, Pfade stehen relativ zu `LIBRARY_ROOT`. Auf dem zweiten Rechner genügt es, `LIBRARY_ROOT` zu setzen; `kg ingest` erkennt Vorhandenes am Hash.
- `chunk_id` und `WorkItem` sind aus `doc_id` und Position abgeleitet. Dieselbe Datei ergibt auf jedem Rechner dieselben IDs. Das macht eine spätere Zusammenführung per `MERGE` möglich.

## 3. Optionen

### A. Staffelstab (Dump und Load)

Ein Rechner ist „Schreiber“. Beim Wechsel: Dienst stoppen, `neo4j-admin database dump`, Datei übertragen, auf dem anderen Rechner `load`, Dienst starten.

- Vorteile: einfach, vollständig, keine eigene Zusammenführungslogik, bewährte Neo4j-Bordmittel.
- Nachteile: Der Dump braucht einen gestoppten Dienst (Neo4j Community kennt keine Online-Sicherung). Die Datei ist groß, weil die Embeddings (rund 205.000 Chunks mit 1.024 Werten) einen großen Teil ausmachen; die Größe ist noch zu messen. Der Empfänger wird komplett überschrieben.
- Regel: Wer zuletzt geschrieben hat, hat den maßgeblichen Stand. Es darf nie auf beiden Rechnern parallel weitergeschrieben werden.

### B. Änderungen je Lauf ausleiten und einspielen (Delta)

Jeder Lauf trägt eine `run_id`. Alles, was ein Lauf geschrieben hat (Zuordnungen, Entitäten, Beziehungen, Chunks neuer Dokumente), wird als JSON-Zeilen-Datei ausgeleitet und auf dem anderen Rechner mit `MERGE` eingespielt.

- Vorteile: zwei Rechner können parallel an verschiedenen Themen oder Dokumenten arbeiten. Kleine Dateien statt Gesamt-Dump.
- Nachteile: eigener Code, der Fehlerfälle (Konflikte, gelöschte Knoten, unterschiedliche Modell- und Prompt-Versionen) beherrschen muss. Entitäten, die auf beiden Seiten gleichzeitig mit gleichem Namen entstehen, brauchen die Regel „gleicher Name und Typ ist dieselbe Entität“ (so wird `entity_id` ohnehin gebildet).
- Voraussetzung: Die Ontologie-Version muss auf beiden Rechnern übereinstimmen; Änderungen daran laufen nur über Git und Mirkos Freigabe.

### C. Gemeinsamer Neo4j-Server

Ein einziger Server (zum Beispiel Heimrechner oder NAS) bedient beide Rechner über das Netz.

- Vorteile: nur ein Stand, kein Abgleich.
- Nachteile: widerspricht der Festlegung „Ports nur lokal“ (KONZEPT Kap. 12) und dem Ziel, auf dem Arbeitsrechner ohne Verbindung nach Hause zu arbeiten. Braucht VPN, Verschlüsselung und Zugriffsschutz. Nur sinnvoll, wenn die Rechner im selben geschützten Netz stehen.

### D. Nur lesende Kopie

Der zweite Rechner bekommt per Dump einen Stand und sucht nur (MCP-Server, Suche). Geschrieben wird dort nicht. Das ist Option A in der einfachsten Form und deckt die Vorgabe aus Kapitel 13 ab (Extraktion zu Hause, Arbeitsrechner nur lesend).

## 4. Bewertung

| Kriterium | A Staffelstab | B Delta | C Server | D Nur lesen |
|---|---|---|---|---|
| Aufwand | gering | hoch | mittel | gering |
| Parallel schreiben | nein | ja | ja | nein |
| Arbeit ohne Verbindung | ja | ja | nein | ja |
| Verträglich mit „Ports nur lokal“ | ja | ja | nein | ja |
| Risiko von Datenverlust | gering, wenn Regel eingehalten | mittel | gering | gering |

**Empfehlung:** D und A zuerst. Sie decken die erwarteten Fälle ab (zu Hause erzeugen, anderswo lesen oder die Schreibrolle bewusst wechseln). B bauen wir erst, wenn zwei Rechner tatsächlich gleichzeitig Neues erzeugen sollen. C wird nicht verfolgt.

## 5. Ablauf Staffelstab

**Vorbereitung auf dem zweiten Rechner (einmalig)**

1. Docker Desktop (oder native Installation, siehe KONZEPT Kap. 13), `git clone`, venv, `pip install -e ".[dev]"`.
2. `.env` mit eigenem `NEO4J_PASSWORD`, API-Schlüsseln und `LIBRARY_ROOT` anlegen.
3. `ollama pull bge-m3` (gleiches Modell wie am Heimrechner, sonst passen die Embeddings nicht).
4. Tesseract und `.tessdata/` einrichten, falls dort OCR laufen soll.
5. Neo4j in derselben Hauptversion starten (aktuell 5.26).

**Wechsel der Schreibrolle (jedes Mal)**

1. Auf dem abgebenden Rechner alle Läufe beenden, `kg backup` (stoppt Neo4j kurz, schreibt `neolibris-<Datum>.dump`, startet wieder).
2. Datei und `reports/` übertragen (NAS, OneDrive oder Stick). Der Dump enthält keine Schlüssel, aber die Literaturinhalte: nur über vertrauenswürdige Wege weitergeben.
3. Auf dem empfangenden Rechner `kg restore <Datei>` (stoppt Neo4j, lädt mit `--overwrite-destination`, startet).
4. Stand prüfen: Anzahl `Document`, `Chunk`, `WorkItem` je Stufe und `Run`-Einträge müssen mit dem Bericht des abgebenden Rechners übereinstimmen.
5. Erst dann auf dem neuen Rechner schreiben. Der alte Rechner gilt ab jetzt als lesend, bis wieder zurückgewechselt wird.

**Neue Literatur**: wird auf dem schreibenden Rechner mit `kg ingest` und `kg embed` aufgenommen. Auf dem lesenden Rechner kommt sie erst mit dem nächsten Dump an. Wird dieselbe Datei auf beiden Rechnern eingelesen, entstehen dieselben IDs, aber die Stände sind danach nicht mehr abgleichbar (siehe Risiken).

## 6. Risiken und Gegenmaßnahmen

| Risiko | Folge | Gegenmaßnahme |
|---|---|---|
| Beide Rechner schreiben, jeder auf seinem Stand | Stände laufen auseinander, ein Dump überschreibt Arbeit | Schreibrolle ist ein bewusster Wechsel; im Dateinamen steht Rechner und Datum; Wechsel wird im Erfahrungsprotokoll vermerkt |
| Andere Neo4j-Hauptversion | `load` schlägt fehl | gleiche Version in `docker-compose.yml` und `.env.example` festschreiben |
| Anderes Embedding-Modell | Suchergebnisse passen nicht zu den vorhandenen Vektoren | `embedding.model` steht in `config.yaml` und am Chunk (`embedding_model`); vor dem Wechsel beide Werte vergleichen |
| Dump im Klartext auf fremdem Gerät | Literaturinhalte und Ergebnisse offen | Datei verschlüsseln (zum Beispiel 7-Zip mit Kennwort), danach löschen |
| Arbeitsrechner mit Vorgaben zur Cloud-Nutzung | Extraktion dort unzulässig | Extraktion nur am Heimrechner, Arbeitsrechner nur lesend (Option D); Vorgaben vorab klären (KONZEPT Kap. 13) |
| `reports/` nicht im Git | Vorfilter-Modell und Urteile fehlen | beim Wechsel mitkopieren; Modell lässt sich aus den Urteilen mit `kg scout --train` neu erzeugen |

## 7. Umsetzungsschritte

| Schritt | Inhalt | Abnahmekriterium |
|---|---|---|
| M1 | `kg backup` und `kg restore` (Docker, `neo4j-admin database dump/load`), Prüfbericht mit Zählungen vor und nach dem Laden | Dump des Heimrechners lässt sich in einem frischen Container laden, Zählungen stimmen überein, Suche liefert dasselbe Ergebnis |
| M2 | Anleitung „Zweiten Rechner einrichten“ im Runbook, Größe des Dumps messen | Zweiter Rechner beantwortet eine Testfrage über den MCP-Server |
| M3 (nur bei Bedarf) | `kg export --run <id>` und `kg import`, Konfliktregeln, Test mit zwei getrennten Läufen | Zwei Läufe auf verschiedenen Rechnern lassen sich zusammenführen, ohne Duplikate und ohne Verlust |

M1 wird vor dem Start der Extraktion (Schritt 1.8) gebaut: Es ist dort die Sicherung, und die Übertragung fällt dabei mit ab.

## 8. Offene Entscheidungen

1. **Rolle des zweiten Rechners:** nur lesend (Option D) oder mit Wechsel der Schreibrolle (Option A)?
2. **Übertragungsweg:** NAS, OneDrive oder Stick? Welche Verschlüsselung ist vorgeschrieben?
3. **Arbeitsrechner:** Gelten dort interne Vorgaben zur Nutzung der Claude- und OpenAI-Schnittstellen? Wenn ja, bleibt dort alles lesend.
4. **Bedarf für Option B:** Sollen zwei Rechner wirklich gleichzeitig Neues erzeugen? Wenn nein, entfällt M3.
