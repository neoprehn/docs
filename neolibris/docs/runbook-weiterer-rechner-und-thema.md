# Runbook – Weiterer Rechner und neues Thema

**Stand:** 26.12.2026 (Schritt 1.10: Vorlagen und Auswertung)  
**Bezug:** [Auswertung der Erfahrungen](auswertung-erfahrungen.md) (Entscheidungen, Standardwerte, Fallstricke), [Ergänzung 02 – Mehrere Rechner](ergaenzung-02-mehrere-rechner.md) (Begründung der Optionen), [Ergänzung 01 – Nachnutzung](ergaenzung-01-nachnutzung-themen-ui.md), [Erfahrungsprotokoll](erfahrungen.md).  
**Zweck:** Schritt-für-Schritt-Anleitung für zwei Fälle, die im Betrieb vorkommen. Das Runbook ersetzt die Konzeptkapitel nicht, es sagt nur, was in welcher Reihenfolge zu tun ist.  

## 1. Zwei Fälle

| | Fall A: gleicher Graph, zweiter Rechner | Fall B: neues Thema, anderer Rechner |
|---|---|---|
| Beispiel | Arbeiten auf Reisen mit dem IAM-Graphen | Fachbücher zur Kinder- und Jugendpsychotherapie (KJP) auf dem Rechner einer anderen Person |
| Was wandert | Code über Git, **Graph als Sicherungsdatei** | Code über Git, **kein Graph** |
| Literatur | liegt über OneDrive auf beiden Rechnern | liegt nur auf dem anderen Rechner |
| Schreiben | immer nur ein Rechner (Staffelstab) | nur dieser Rechner, es gibt keinen Abgleich |
| Schlüssel und Budget | je Rechner eine eigene `.env` | eigene Schlüssel, eigenes Budget der anderen Person |

**Warum bei Fall B kein Graph übertragen wird:** Der Graph enthält die Inhalte der IAM-Literatur (Texte, Embeddings, Beziehungen). Für ein fremdes Thema ist er unbrauchbar, beim Weitergeben stellt sich die Frage der Nutzungsrechte an den Buchtexten, und ein bestehender Graph würde die Auswahl (Scout) und die Ontologie für das neue Thema nur verwirren. Ein leerer Graph ist der richtige Start. Übertragen wird das Konzept: Code, Prompts, Kern-Ontologie, Konfiguration und dieses Runbook.

## 2. Rechner einrichten (beide Fälle)

Voraussetzungen: Docker Desktop, Git, Python ab 3.11, möglichst 16 GB RAM oder mehr (Neo4j ist auf 4 GB Heap und 2 GB Page Cache eingestellt). Mit Internet, weil Images, das APOC-Plugin und das Embedding-Modell geladen werden.

1. **Code holen**, nicht in einen OneDrive-Ordner. Unter Windows am besten nach `D:\Entwicklung\neolibris`, weil `.mcp.json` diesen Pfad fest enthält (sonst dort anpassen).

    ```powershell
    git clone https://github.com/neoprehn/neolibris.git D:\Entwicklung\neolibris
    cd D:\Entwicklung\neolibris
    py -m venv .venv
    .venv\Scripts\pip install -e ".[dev]"
    ```
2. **`.env` anlegen** (Vorlage `.env.example`): `NEO4J_PASSWORD` neu vergeben, `ANTHROPIC_API_KEY` (und bei Bedarf `OPENAI_API_KEY`) eintragen, `LIBRARY_ROOT` auf den Literaturordner dieses Rechners setzen. Die Datei kommt nie ins Git.
3. **`config.yaml` prüfen**: `library.include` nennt die Unterordner von `LIBRARY_ROOT`, die gelesen werden, `budget.max_eur_per_run` die Obergrenze je Lauf.
4. **Dienste starten**, Embedding-Modell laden, Datenbank vorbereiten:

    ```powershell
    docker compose up -d
    docker exec neolibris-ollama ollama pull bge-m3
    .venv\Scripts\python.exe -m kg.cli init
    ```
    Ollama läuft standardmäßig auf der CPU (deutlich langsamer beim Embedding). Mit NVIDIA-Grafikkarte in `.env` die Zeile `COMPOSE_FILE=docker-compose.yml;docker-compose.gpu.yml` eintragen (Vorlage in `.env.example`), dann startet Ollama mit GPU.
5. **Funktionstest:** `.venv\Scripts\python.exe -m kg.cli llm-test --agent scout` (prüft Schlüssel, Modell und strukturierte Ausgabe mit wenigen Token).
6. **Optional Tesseract** und `.tessdata/` (Sprachen `deu`, `eng`, `osd`), wenn gescannte Seiten gelesen werden sollen (OCR).

Aufruf der Befehle ab hier immer `.venv\Scripts\python.exe -m kg.cli <Befehl>` aus dem Projektordner (`kg.exe` kann durch Richtlinien gesperrt sein).

## 3. Fall A – Graph auf den zweiten Rechner bringen

1. Auf dem abgebenden Rechner alle Läufe beenden, dann `kg backup`. Das stoppt Neo4j kurz und legt `backups/neolibris-<Zeit>.dump` und eine `.json` mit Zählungen an (rund 2,3 GB).
2. Beide Dateien und aus `reports/` das Vorfilter-Modell (`scout-prefilter-<thema>.npz`) und die Urteile (`scout-labels-<thema>.json`) über OneDrive (oder Stick) übertragen. **Nie die laufende Datenbank oder die venv synchronisieren**, nur fertige Dateien.
3. Auf dem empfangenden Rechner nach Abschnitt 2 einrichten, dann `kg restore <Datei>.dump --yes`. Der Befehl prüft die Zählungen gegen die `.json`.
4. Ab jetzt schreibt **nur dieser** Rechner. Der abgebende Rechner liest höchstens. Für den Rückweg gilt dasselbe in die andere Richtung.
5. Neue Literatur nur auf dem schreibenden Rechner einlesen (`kg ingest`, `kg embed`).

Der Dump enthält die Buchinhalte: nur über vertrauenswürdige Wege weitergeben, auf fremden oder dienstlichen Geräten vorher die Regeln klären.

## 4. Fall B – Neues Thema aufbauen

Die Schritte entsprechen Phase 1 des Konzepts. Je Schritt steht, wer entscheidet und was automatisch läuft. Die Kosten stammen aus dem IAM-Pilot (Stand Dezember 2026); sie wachsen mit der Zahl der Textabschnitte (Chunks), nicht mit der Zahl der Bücher.

| # | Schritt | Entscheidung durch Mensch | Automatisch | Befehl |
|---|---|---|---|---|
| 1 | Rahmen klären | Welche Ordner, welche Sprache, welches Budget; Datenschutz und Urheberrecht (Abschnitt 6) | – | – |
| 2 | Einlesen | Welche Unterordner (`library.include`) | Text, Seiten, Abschnittsgliederung, Chunks, OCR bei Scans | `kg ingest --dry-run`, dann `kg ingest` |
| 3 | Einbetten | – | Vektor je Chunk mit `bge-m3` (lokal, kostenlos, fortsetzbar) | `kg embed` |
| 4 | Thema anlegen | Unterthemen als Suchanfragen, Abgrenzung mit Gegenbeispielen, Beispielabschnitte | – | `topics/_vorlage.yaml` nach `topics/<id>.yaml` kopieren |
| 5 | Ontologie-Modul | Typen und Beziehungen des Fachgebiets (Freigabe durch die Fachperson) | Vorschläge aus Kompetenzfragen und Probeextraktion | `ontology/_vorlage.yaml` nach `ontology/<id>.yaml` kopieren |
| 6 | Scout kalibrieren | Stichproben beurteilen (mindestens 30 je Runde), Prompt nachschärfen | Ähnlichkeit, trainierter Vorfilter, Beurteilung der Grauzone | `kg scout --topic <id> --calibrate`, `--label 1500`, `--train`, `--dry-run`, dann ohne |
| 7 | Probeextraktion | Zwei Kapitel sichten; Ontologie-Vorschläge entscheiden | Extraktion, Regelprüfung, Prüfer, Sichtungsblatt | `kg extract --topic <id> --section "<Kapitel>" --review-all` |
| 8 | Entitäten zusammenführen | Unsichere Paare entscheiden (Voreinstellung: getrennt lassen) | Kandidaten, Modellurteil, `SAME_AS` mit Rücknahme | `kg resolve`, `kg resolve-judge`, `kg resolve-apply --dry-run`, dann ohne (je `--topic <id>`) |
| 9 | Massenlauf | Budget je Lauf; ob `grenz` mit dazukommt; Freigabe der Kosten nach `--dry-run` | Extraktion mit 20 % Prüfstichprobe im Batch, fortsetzbar | `kg backup`, `kg extract --topic <id> --batch --dry-run`, kleine Probe mit `--limit 600`, dann ohne `--limit` |
| 10 | Nutzen | – | Suche, MCP-Server (nur lesend) | `kg search`, `.mcp.json` |

### Zu den Schritten

**1 Rahmen.** Ein Graph je Thema und je Rechner, mit eigenem `neolibris`-Compose-Projekt. Die Budgetgrenze `budget.max_eur_per_run` ist ein Abbruch je Lauf, kein Gesamtbudget.

**4 Thema anlegen.** `topics/<id>.yaml` enthält `topic_id`, `name`, `description` und `description_en`, den Verweis `ontology`, die Abgrenzung `scope_note`, Beispiele für `ja`, `grenz` und `nein` (`examples`) und 10 bis 20 Suchanfragen `scout_queries`. Anfragen möglichst englisch oder zweisprachig formulieren, weil die Vektorsuche mit englischen Anfragen besser trifft. Die Abgrenzung ist die wichtigste Entscheidung: In einer gemischten Bibliothek liegen viele Nachbarthemen (im IAM-Pilot Sicherheit, Revision, Programmierung). Gegenbeispiele aus der eigenen Bibliothek gehören in `examples.negative`.

**5 Ontologie-Modul.** Die Ontologie hat drei Ebenen (Aufteilung seit v0.3, siehe `ontology/v0.3-aufteilung.md`). Der Kern (`ontology/core.yaml`: Concept, Principle, Process, ProcessStep, Actor, Requirement, Standard, StandardClause und 13 Beziehungen) ist themenneutral und bleibt. Das Sicherheitsmodul (`ontology/security.yaml`: Control, Risk, Threat und 6 Beziehungen) bindet nur ein, wer Schutz, Risiko und Anforderungen behandelt. Das Themenmodul `ontology/<id>.yaml` ergänzt die Typen und Beziehungen des Fachgebiets und steht mit `extends: core` (oder `extends: security`) auf der passenden Ebene; Beispiele für Kerntypen kommen über `type_additions`, Regeln für den Extraktor über `extraction_notes`. Herleitung in dieser Reihenfolge, wie in `ontology/` für IAM: Kompetenzfragen (Welche Fragen soll der Graph beantworten?), Begriffe aus drei bis fünf Probekapiteln, daraus Typen, daraus Beziehungen mit fester Richtung, Regeln (Benennung, Belegpflicht), Probeextraktion an zwei bis drei Seiten. **Die Fachperson gibt die Ontologie frei**; Änderungen danach nur mit ihrer Freigabe und mit neuer Versionsnummer.

**6 Scout.** Ablauf wie in Schritt 1.7 (Erfahrungsprotokoll): Ähnlichkeit zu den Suchanfragen, darunter ist ein Abschnitt irrelevant; für die Grauzone trainiert `--label`/`--train` einen Vorfilter aus 1.500 Modellurteilen (spart rund drei Viertel der Aufrufe), die verbleibenden Chunks beurteilt ein günstiges Modell. Vor dem Vollauf mit `--limit` einen kleinen Lauf machen und Stichproben beurteilen; Zielwert mindestens 70 % der `ja` bestätigt. Die Schwellen sind je Thema zu kalibrieren (`kg scout --topic <id> --calibrate`, Kosten unter 1 USD) und stehen im Abschnitt `scout:` der Themendatei `topics/<id>.yaml`; sie überschreiben die Werte in `config.yaml`, die nur als Voreinstellung gelten.

**7 Probeextraktion.** Ein Kapitel, das für das Thema typisch ist, danach ein zweites mit anderem Charakter. Das Sichtungsblatt zeigt je Chunk Text, Aussagen und Urteil des Prüfers. Im IAM-Pilot fehlte nach dem ersten Kapitel der Typ `ProcessStep`; erst die Ontologie v0.2 brachte 21 statt 4 von 24 Chunks durch die Prüfung. Das erste Kapitel ist darum ein Test der Ontologie, nicht der Modelle. Mit `kg extract --undo <run_id>` lässt sich jeder Lauf zurücknehmen.

**9 Massenlauf.** Vorher `kg backup` und `--dry-run`, dann eine Probe mit `--limit 600` im Batch und die Zahlen ansehen (Anteil `needs_human`, Prüfquote, Kosten je Chunk). Im IAM-Pilot (11.606 Chunks, Extraktor Sonnet, Prüfer gpt-5.5 bei 20 % der Chunks, Batch mit Cache) kostete der Lauf 139 USD, rund 0,012 USD je Chunk, und dauerte etwa viereinhalb Stunden. `budget.max_eur_per_run` ist der Abbruch je Lauf (Einheit USD) und muss dafür angehoben werden; `batch.group_size` bestimmt, wie oft geschrieben wird. Den Lauf losgelöst vom Terminal starten; ein Abbruch verliert nur die laufende Gruppe, derselbe Befehl setzt fort. `grenz`-Chunks nimmt `kg extract --promote-borderline` nachträglich auf (nur nach Entscheidung der Fachperson). Die Ontologie-Vorschläge des Extraktors stehen im Protokoll und sind vor einem Folgelauf zu entscheiden.

## 5. Was beim Themenwechsel am Kern anzupassen ist

Der Code ist themenneutral; Thema, Ontologie-Modul, Abgrenzung und Beispiele stehen in Dateien. Offen oder zu beachten:

- **Thema angeben:** `scout`, `extract` und `resolve` verlangen `--topic <id>` (keine Voreinstellung mehr), damit ein Lauf nie versehentlich auf dem falschen Thema startet.
- **Kern und Sicherheitsmodul:** Seit v0.3 enthält der Kern nur Typen, die in jedem Fachgebiet vorkommen. Control, Risk und Threat liegen im Sicherheitsmodul; ein Thema wie KJP erbt von `core` und bekommt sie nicht angeboten. Braucht das Thema ähnliche Begriffe (etwa Risikofaktoren), legt es dafür eigene Typen an. Ändert das Thema den Kern, ist das eine Ontologie-Änderung und braucht Freigabe.
- **Prompts:** `prompts/extract.md` und `prompts/review.md` sind themenneutral (ab Version 0.4 und 0.3). Themenspezifische Regeln gehören in `extraction_notes` des Moduls, nicht in den Prompt.
- **Sprache:** Hauptnamen der Entitäten sind englisch, deutsche Bezeichnungen stehen in `aliases_de`. Bei deutschsprachiger Literatur ist die Gegenrichtung zu bedenken: Die Quellen sind dann deutsch, die Hauptnamen aber englisch; ob das gewünscht ist, ist eine Entscheidung der Fachperson (Regel in `ontology/core.yaml`, Abschnitt `naming`).
- **Prüfer:** Der Prüfer kommt von einem anderen Anbieter als der Extraktor (`agents.reviewer` in `config.yaml`). Das ist Absicht und sollte bleiben.

## 6. Datenschutz und Urheberrecht vor Schritt 2

- **Personenbezug:** Enthalten die Bücher Fallbeispiele oder Falldarstellungen echter Personen, dürfen diese nicht an Cloud-Anbieter gehen. Einlesen und Einbetten laufen vollständig lokal; ab Scout und Extraktion (und bei `kg figures`, das Seitenbilder an ein Vision-Modell schickt) werden Inhalte an die Anbieter übermittelt. Bei sensiblen Quellen ein lokales Modell über Ollama einsetzen (Qualität und Geschwindigkeit sind begrenzt) oder die betroffenen Abschnitte ausnehmen.
- **Nutzungsrechte:** Prüfen, ob die Lizenz der Bücher die Verarbeitung durch Dienste Dritter erlaubt. Der Graph enthält Textauszüge (Chunks und Belegzitate), nicht nur Fakten. Weitergabe des Graphen oder der Sicherung nur, wenn das gedeckt ist.
- **Schlüssel:** Jede Person nutzt ihre eigenen API-Schlüssel und ihr eigenes Budget.

## 7. Beispiel: Themenmodul für KJP (Entwurf zur Fachfreigabe)

Nur als Anschauung gedacht; Typen, Beziehungen und Abgrenzung legt die Fachperson fest.

| Bereich | Entwurf |
|---|---|
| Kern, übernehmen (`extends: core`, ohne Sicherheitsmodul) | Concept, Principle, Process, ProcessStep, Actor, Standard (Leitlinie), StandardClause (Empfehlung) |
| Neue Typen | Disorder (Störungsbild), DiagnosticCriterion, Intervention, Instrument (Test, Fragebogen), Finding (Wirksamkeitsbefund mit Studie), RiskFactor, AgeGroup |
| Neue Beziehungen | HAS_CRITERION, TREATED_BY, ASSESSED_BY, COMORBID_WITH, EVIDENCED_BY (mit Evidenzgrad), CONTRAINDICATED_FOR, APPLIES_TO |
| Kompetenzfragen (Beispiele) | Welche Verfahren sind für welches Störungsbild in welchem Alter empfohlen? Welche Befunde stützen oder widersprechen sich? Welche Instrumente erfassen welches Störungsbild? |
| Abgrenzung | Aufnehmen: Diagnostik, Therapie, Entwicklung, Elternarbeit, Evidenz. Nebenan (`grenz`): Erwachsenenpsychotherapie, Berufsrecht. Nicht: Praxisverwaltung, Abrechnung |
