# Erfahrungsprotokoll

Chronologisch, Struktur gemäß KONZEPT.md Kap. 10a.

## [31.10.2026] Schritt 1.0a – Hardware ausmessen

- Was getan: Hardware und Docker erfasst, GPU-Zugriff im Container getestet, Metadaten der möglichen Literaturordner ausgewertet. Steckbrief in `docs/hardware.md`.
- Was funktioniert hat: Der Container sieht die GPU ohne weitere Einrichtung; Docker Desktop bringt die NVIDIA-Runtime mit.
- Probleme und Lösung: Die Bibliothek weicht vom Konzept ab. Statt rund 500 Dokumenten liegen 1.541 PDF in `Literatur` und 216 PDF in `Bücher`, zusammen 9,5 GB. `Normen` enthält weitere 28.489 PDF (28,2 GB). 1.710 der 1.757 PDF aus `Literatur` und `Bücher` sind nur in der Cloud vorhanden, Annahme A3 ist also noch nicht erfüllt. Bis zur Klärung bleibt `LIBRARY_ROOT` leer.
- Entscheidungen (mit Begründung): Keine. Umfang der Bibliothek und `LIBRARY_ROOT` entscheidet Mirko.
- Finale Parameter: GPU GTX 1650 mit 4 GB VRAM.
- Aufwand: wenige Minuten, keine API-Kosten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Bei einem neuen Thema nichts; die Hardware wird einmal je Rechner erfasst.
- Was automatisch laufen kann: Hardware-Erfassung, GPU-Test, Zählung von Dokumenten und reinen Cloud-Dateien.

## [31.10.2026] Schritt 1.0 – Repository und Infrastruktur

- Was getan: Git-Repository mit `neoprehn/neolibris` verbunden (privat), `new_chat_rule.md`, `.env.example`, `.env`, `.gitignore`, `docker-compose.yml`, `config.yaml` und `topics/_vorlage.yaml` angelegt, Neo4j und Ollama gestartet, `bge-m3` geladen.
- Was funktioniert hat: `docker compose up` startet beide Dienste gesund. Neo4j-Browser antwortet unter `localhost:17474`, APOC 5.26.32 ist aktiv. Ollama liefert 1.024-dimensionale Embeddings zu 100 % auf der GPU. Stichprobe: „Rezertifizierung von Zugriffsrechten“ zu „access recertification campaign“ 0,71, zu „Rezept für Apfelkuchen“ 0,29.
- Probleme und Lösung: Die Konzept-Ports 7474 und 7687 belegt `iam-neo4j`, daher 17474 und 17687 sowie `server.bolt.advertised_address` passend gesetzt. Die Abnahme „Browser unter 7474“ gilt entsprechend für 17474.
- Entscheidungen (mit Begründung):
  - Benannte Volumes für Neo4j-Store und Ollama-Modelle statt Bind-Mounts: Ein Store auf einem Windows-Laufwerk ist in der Docker-VM langsam und anfällig; `iam` macht es aus demselben Grund so. Logs und Import bleiben unter `data/`. Die Sicherung läuft ohnehin über `neo4j-admin database dump`.
  - Neo4j 5.26.32 (LTS) statt 2026.10: bewährt auf diesem Rechner durch `iam`, Image bereits vorhanden. In Phase 3 muss der Arbeitsrechner dieselbe Hauptversion nutzen.
  - `reviewer` zunächst auf Claude, bis Kap. 14 Nr. 5 entschieden ist.
  - `src/kg/`, `.mcp.json` und `ontology/iam.yaml` bewusst noch nicht angelegt; sie gehören zu den Schritten 1.1, 1.5 und 1.6a.
- Finale Parameter: Neo4j-Heap 4 GB, Pagecache 2 GB, Embedding `bge-m3`, Dimension 1.024, `num_ctx` 4.096 (Ollama-Standard bei 4 GB VRAM).
- Aufwand: eine Sitzung, keine API-Kosten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Bei einem neuen Thema nichts; die Infrastruktur ist themenneutral. Je Rechner: `LIBRARY_ROOT` und API-Schlüssel.
- Was automatisch laufen kann: Start der Dienste, Laden der Modelle, Gesundheitsprüfung.

## [31.10.2026] Schritt 1.1 – Python-Paket `kg`, `kg init`

- Was getan: Paket `kg` unter `src/kg/` mit CLI (`typer`), Konfigurations-Loader für `config.yaml` und `.env` und `kg init`. Es legt Constraints für `doc_id`, `chunk_id`, `topic_id`, `item_id`, `run_id` und `entity_id` an, Indizes auf `sha256`, `rel_path` und die Arbeitswarteschlange sowie den Vektorindex `chunk_embedding`.
- Was funktioniert hat: Alle Abhängigkeiten gibt es als fertige Wheels für Python 3.14, eine ältere Version war nicht nötig. `kg init` lief zweimal ohne Änderung, `--dry-run` zeigt die Statements an. Drei Tests bestanden, davon ein Integrationstest gegen Neo4j.
- Probleme und Lösung:
  - Typer macht aus einem einzelnen Befehl den Hauptbefehl, `kg init` wurde nicht erkannt. Ein `@app.callback()` erzwingt die Befehlsstruktur, die mit den weiteren Befehlen ohnehin kommt.
  - Neo4j 5.26 legt Vektorindizes standardmäßig mit Quantisierung an. Für die erwartete Größe unkritisch, ein Wechsel von Modell oder Dimension erzwingt aber einen neuen Index. `kg init` bricht in dem Fall ab, statt still einen falschen Index zu behalten.
- Entscheidungen (mit Begründung):
  - `entity_id` bekommt schon jetzt eine Eindeutigkeitsbedingung, weil Ergänzung 01 stabile Entitäts-IDs verlangt. Später wäre sie nur mit Aufwand nachzurüsten.
  - Die Pakete `anthropic` und `openai` kommen erst in Schritt 1.6b dazu, `pymupdf` in 1.2.
  - Cosine-Ähnlichkeit, da `bge-m3` darauf trainiert ist.
- Finale Parameter: Vektorindex 1.024 Dimensionen, cosine, HNSW `m` 16 und `ef_construction` 100 (Neo4j-Standard).
- Aufwand: eine Sitzung, keine API-Kosten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Nichts; das Schema ist themenneutral und wird einmal je Datenbank angelegt.
- Was automatisch laufen kann: `kg init`, bei Bedarf als Teil jedes Starts.

## [31.10.2026] Schritt 1.2 – Ingestion und Chunking (IAM-Buch)

- Was getan: `kg ingest` liest PDFs mit `pymupdf`, bildet `doc_id` als SHA-256 des Inhalts, speichert den Pfad relativ zu `LIBRARY_ROOT`, zerlegt den Text in Chunks (ca. 800 Tokens, 100 Überlappung, keine Chunks über Kapitelgrenzen) und schreibt `Document`, `Chunk`, `PART_OF`, `NEXT_CHUNK` und `FIRST_CHUNK` nach Neo4j. Getestet mit `Bücher/Identity and Access Management.pdf`: 649 Seiten, 352 Chunks, rund 213.000 Tokens (genähert).
- Was funktioniert hat:
  - Zweiter Lauf erfasst nichts neu, ohne die Datei zu öffnen. `--dry-run` zeigt Seiten, Chunks und Textlayer-Befund ohne zu schreiben.
  - `doc_id` stimmt mit einer unabhängigen SHA-256-Berechnung überein.
  - Abnahme übererfüllt: Statt 5 Chunks habe ich alle 352 gegen das PDF geprüft (Wortabdeckung auf dem angegebenen Seitenbereich). 351 liegen bei mindestens 95 %, einer bei 94 %. Gedruckte Seitenzahlen (`page_label_start/end`) stehen zusätzlich zum PDF-Seitenindex am Chunk, weil beide nach vorn verschoben sind (PDF-Seite 100 ist Buchseite 69).
- Probleme und Lösung:
  - **200 von 649 Seiten haben keinen Textlayer** (31 %), in zusammenhängenden Blöcken mitten im Buch. Es sind keine Leerseiten, sondern gescannte Anhänge (z. B. der Implementierungsleitfaden zum Access Review and Certification Tool). Sie werden erkannt, in `pages_without_text` am Dokument vermerkt und im Lauf gemeldet, aber nicht übersprungen oder verworfen. `has_text_layer` ist nur bei mehr als 50 % Textseiten wahr, hier also wahr, obwohl ein Drittel fehlt. Wer Lücken sucht, muss `pages_without_text` prüfen.
  - Laufköpfe standen im Text, weil der Randfilter bei 5 % der Seitenhöhe zu eng war (Köpfe liegen bei 5–6,4 %). Mit 8 % und Ausnahme für Abbildungs- und Tabellenunterschriften sind sie weg.
  - Punktlinien im Inhaltsverzeichnis („Sensors…… 59“) kosten Tokens ohne Inhalt und werden auf „…“ gekürzt.
  - Meine erste Stichprobenprüfung mit 70 Zeichen am Stück schlug fehl, weil der Chunk Textblöcke in Leserichtung ordnet und die einfache Seitenextraktion nicht. Verlässlicher ist der Vergleich über Wörter, nicht über Zeichenfolgen.
- Entscheidungen (mit Begründung):
  - `ingest_status` (`ingesting`, `complete`, `failed`) am Dokument: Nur `complete` wird übersprungen, ein abgebrochener Lauf setzt sauber fort, fehlerhafte Dateien werden mit Fehlertext vermerkt und beim nächsten Lauf erneut versucht.
  - Tokens werden über 4 Zeichen je Token genähert (`config.yaml`), eine echte Tokenisierung ist für die Chunkgröße nicht nötig.
  - Der Abschnittspfad kommt aus dem PDF-Inhaltsverzeichnis (hier 305 Einträge) und gilt seitenweise. Beginnt auf einer Seite ein neuer Abschnitt, gilt der neue Pfad für die ganze Seite. Fehlt ein Inhaltsverzeichnis, bleibt der Pfad leer.
  - Chunkanfänge können auf der Seite davor liegen, weil die Überlappung mitzählt. `page_start` gibt deshalb die früheste Seite mit Text des Chunks an.
- Finale Parameter: 800 Tokens, 100 Überlappung, 4 Zeichen je Token, Randfilter 8 % bei höchstens 100 Zeichen, Textlayer ab 50 % Textseiten, mindestens 30 Zeichen je Chunk.
- Aufwand: eine Sitzung, keine API-Kosten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Nichts; die Ingestion ist themenneutral. Je Bibliothek: welche Ordner einbezogen werden und wie mit gescannten Seiten umgegangen wird (überspringen oder OCR).
- Was automatisch laufen kann: Einlesen neuer Dokumente (erkannt per Hash), Textlayer-Prüfung, Fehlerbericht.

## [31.10.2026] Schritt 1.3 – Embedding über Ollama

- Was getan: `kg embed` berechnet fehlende Embeddings mit `bge-m3` in Batches von 32 und speichert sie am Chunk (`embedding`, `embedding_model`). `kg search` fragt den Vektorindex ab. Alle 352 Chunks des IAM-Buchs sind eingebettet.
- Was funktioniert hat: Der Lauf ist fortsetzbar und verarbeitet nur Chunks ohne Embedding zum konfigurierten Modell, ein Modellwechsel würde also automatisch alles neu einbetten. Durchsatz 1,3 s je Chunk auf der GTX 1650. Englische Anfragen liefern sauber das Kapitel „Access Review and Certification“ (Buchseiten 437–458).
- Probleme und Lösung:
  - Einzelne deutsche Wörter wie „Rezertifizierung“ treffen weniger sicher: Die richtige Stelle liegt auf Platz 2 und 4, dazwischen drängeln sich Tabellen des Credential-Reifegradmodells. Ursache ist vermutlich eine schwächere sprachübergreifende Suche, bei Fachbegriffen mit deutscher Zusammensetzung („Funktionstrennung“, „Verzeichnisdienst“) bleiben die Treffer im Test ganz aus.
  - Der erste Test mit 4 Anfragen reichte nicht für eine Entscheidung. Deshalb Test mit 20 Anfragen (10 Themen, je Deutsch und Englisch) in `scripts/eval_embedding.py`.
- Entscheidungen (mit Begründung):
  - `bge-m3` bleibt. Es ist das einzige Kandidatenmodell, ein Vergleich mit anderen lohnt erst mit deutschen Dokumenten (Schritt 1.6), weil das IAM-Buch rein englisch ist und deutsche Anfragen hier sprachübergreifend suchen müssen.
  - Der Kapitelpfad bleibt dem Text vorangestellt (`include_heading`): Der Test zeigt keinen Unterschied (Precision@5 Deutsch 0,44 mit gegenüber 0,42 ohne, Englisch 0,68 gegenüber 0,72). Ein Neuaufbau brächte nichts.
  - Abnahme „Rezertifizierung findet passende Chunks, auch englische“: knapp erfüllt. Die Abnahme wurde bewusst am englischen Buch geprüft, die Schwäche bei deutschen Anfragen ist die offene Folgefrage.
- Finale Parameter: Modell `bge-m3`, 1.024 Dimensionen, Batch 32, Kapitelpfad im Embedding. Precision@5 (grobe Stichwortdefinition, Untergrenze): Englisch 0,72, Deutsch 0,42.
- Aufwand: 7 Minuten Rechenzeit für das Buch, keine API-Kosten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Sprache der Themenbeschreibung und der Beispiele. Bei überwiegend englischer Literatur englisch oder zweisprachig formulieren, sonst findet die Vorfilterung des Scouts weniger.
- Was automatisch laufen kann: `kg embed` für alle neuen Chunks, Wiederaufnahme nach Abbruch.

## [31.10.2026] Schritt 1.5 – Lesender MCP-Server und Hybridsuche (in Arbeit)

- Was getan: Volltextindex `chunk_fulltext` in `kg init`, `kg/search.py` (Vektorsuche je Formulierung plus Stichwortsuche, Rangfusion per RRF), `kg/mcp_server.py` mit `search_chunks`, `get_chunk_context`, `get_schema`, `read_cypher`, `.mcp.json` und Vorlage `docs/mcp-vorlage.json` für Folgeprojekte. `kg search` nutzt jetzt dieselbe Hybridsuche.
- Was funktioniert hat: Als echter MCP-Client getestet. Eine deutsche Frage zur Rezertifizierung, ergänzt um englische Formulierungen und Stichwörter, liefert als Erstes Buchseite 437 (Kapitelanfang „Access Review and Certification“), dann 458–460 und 457. Ein Schreibversuch über `read_cypher` wird abgelehnt, es entsteht kein Knoten.
- Probleme und Lösung:
  - Die MCP-Bibliothek ist in Version 2 umgebaut (`MCPServer` statt `FastMCP`); die Schnittstelle habe ich im installierten Paket nachgesehen statt zu raten.
  - Deutsche Anfragen ohne Hilfe treffen falsch: „Funktionstrennung“ landet bei „Functional Roles“, weil „Funktions…“ ähnlich klingt. Mit Übersetzung und Stichwörtern kommen die Regeln und Einschränkungen von Rollen. Das Buch behandelt „Segregation of Duties“ nur knapp (7 Chunks), der Befund liegt also auch am Inhalt.
  - Der Treffer „Bibliography“ bei der Stichwortsuche ist Rauschen: Literaturverzeichnisse und Inhaltsverzeichnisse sollten später gefiltert oder abgewertet werden.
- Entscheidungen (mit Begründung):
  - Eigener Server statt des offiziellen Neo4j-MCP: kann Anfragen einbetten, hält Zugangsdaten aus der Konfiguration heraus, Schreibsperre ist technisch erzwungen. Folge: Wir pflegen ihn selbst, ein Folgeprojekt braucht dazu den Pfad zur venv von neolibris.
  - Volltextanalyse ohne Stoppwörter und Stemming (`standard-no-stop-words`), weil die Literatur zweisprachig ist. Wer „provision“ und „provisioning“ finden will, nutzt `provision*`.
  - Die Übersetzung deutscher Fragen übernimmt Claude, nicht der Server: keine Zusatzkosten, keine zweite Modellstufe, und Claude kennt die Absicht der Frage.
- Finale Parameter: RRF-Konstante 60, je Quelle 30 Kandidaten, höchstens 25 Treffer, Textauszug 1.500 Zeichen, höchstens 200 Zeilen bei `read_cypher`.
- Aufwand: eine Sitzung, keine API-Kosten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Nichts; der Server ist themenneutral.
- Was automatisch laufen kann: Suche, Kontextabruf und Abfragen durch Claude; die Freigabe der `.mcp.json` je Projekt erteilt der Nutzer einmal.

## [31.10.2026] Schritt 1.4 – Spike Graph-Builder-Kompatibilität

- Was getan: Graph Builder (Neo4j Labs, Commit `a728de6`) lokal gebaut und mit unserem Neo4j verbunden, Details in `docs/graph-builder.md`. Vorher Sicherung mit `neo4j-admin database dump` (6 MB), damit auch das Verfahren aus Kap. 12 einmal erprobt ist. Befehl `kg graphbuilder-prepare` ergänzt die Eigenschaften, die er erwartet.
- Was funktioniert hat: Beziehungsmodell passt, nur Eigenschaftsnamen wichen ab (`fileName`, `status`, `Chunk.id`, `page_number`). Backend listet das IAM-Buch mit 352 Chunks; die Chunk-Ansicht liefert 1 Dokument, 50 Chunks und 58 Beziehungen. Das Verbinden verändert unsere Datenbank nicht (keine neuen Indizes, Embeddings unverändert). Befehl ist wiederholbar.
- Probleme und Lösung:
  - Die Standardports 8000 und 8080 sind auf diesem Rechner belegt (`iam-backend`, `bio-verwaltung`), und das mitgelieferte Compose bindet an alle Adressen. Eigene Compose-Datei mit 18000/18080 an `127.0.0.1`, gebaut aus dem Klon, ohne ihn zu ändern.
  - Der Graph Builder schlüsselt Dokumente nach `fileName`. Dateinamen allein wären in der Bibliothek nicht eindeutig, daher `fileName = rel_path`.
  - Er verbindet mit denselben Zugangsdaten und hat damit Schreibrechte (`write_access: true`). Neo4j Community hat keine eingeschränkten Benutzer. Gegenmaßnahme: nur bei Bedarf starten, Sicherung, Hinweis in der Doku.
- Entscheidungen (mit Begründung):
  - Angleichung als eigener Befehl statt im Ingest: Unser Modell bleibt unabhängig vom Graph Builder, falls er später entfällt. Entscheidung über Dauerbetrieb bleibt bei Kap. 14 Nr. 3.
  - Dem Backend keine LLM-Schlüssel mitgegeben: Er soll nur anzeigen.
  - `page_number` im Graph Builder ist die PDF-Seite, nicht die gedruckte Buchseite.
- Finale Parameter: Ports 18080 (Oberfläche) und 18000 (Backend), nur `127.0.0.1`, 2 Worker.
- Aufwand: eine Sitzung, Image-Build rund 15 Minuten, keine API-Kosten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Nichts; der Graph Builder ist themenneutral.
- Was automatisch laufen kann: Start und Stopp der Dienste, Setzen der Zusatzeigenschaften nach jedem Ingest.
- Abnahme: Mirko hat die Oberfläche geprüft. „Generated Graph“ zeigt das Buch mit 50 Chunks je Ansicht, verbunden über `PART_OF`, dazwischen die `NEXT_CHUNK`-Kette. Die Knoten sind mit dem relativen Pfad beschriftet, der in der Ansicht abgeschnitten wird.

## [01.11.2026] Schritt 1.5 – Abnahme und Doku-Veröffentlichung

- Was getan: Abnahme von Schritt 1.5 in einer frischen Claude-Code-Sitzung; `.mcp.json` freigegeben, Server `neolibris` steht unter „Project“ auf „Connected“. Außerdem die Doku über ein öffentliches Doku-Repo auf Read the Docs veröffentlicht.
- Was funktioniert hat: `search_chunks` mit übersetzten Formulierungen und Stichwörtern („segregation of duties“, „SoD“) liefert die einschlägigen Chunks des IAM-Buchs mit Titel und gedruckter Seite (S. 489–494, 516–517). Ein Schreibversuch über `read_cypher` (`CREATE`) wird abgelehnt, danach existiert kein Testknoten.
- Probleme und Lösung:
  - Read the Docs (Community) kann nicht aus privaten Repos bauen; der Build bricht nach 2 s mit „Unknown problem“ ab. Lösung wie bei IAM: GitHub Action spiegelt den Doku-Stand nach `neoprehn/docs` (Ordner `neolibris/`), dort baut RTD mit Konfigurationspfad `neolibris`.
  - RTD löst Pfade in der Konfigurationsdatei relativ zum Repo-Root auf; der Workflow schreibt sie deshalb auf `neolibris/…` um. `KONZEPT.md` liegt außerhalb von `docs/` und wird beim Spiegeln als `docs/konzept.md` eingesetzt, weil das Elternverzeichnis im Doku-Repo fehlt.
  - Das Secret `DOCS_MIRROR_TOKEN` gilt je Repo und muss in jedem spiegelnden Repo neu eingetragen werden.
- Entscheidungen (mit Begründung): Spiegel-Repo statt Veröffentlichung des Code-Repos, damit Quellcode und Verlauf privat bleiben; es wird nur der aktuelle Snapshot der Doku kopiert.
- Aufwand: eine Sitzung, keine API-Kosten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Welche Dokumente öffentlich sein dürfen (der Spiegel veröffentlicht alles unter `docs/`, auch `mcp-vorlage.json` mit lokalem Pfad); Ablaufdatum des Tokens im Blick behalten.
- Was automatisch laufen kann: Spiegeln bei jedem Push auf `main`, Bauen auf Read the Docs.

## [01.11.2026] Schritt 1.6-OCR – Texterkennung für Bildseiten

- Was getan: Seiten ohne Textlayer werden beim Einlesen per OCR gelesen (`ocr:` in `config.yaml`, Code in `src/kg/ingest/reader.py`). Tesseract 5.4 per `winget install UB-Mannheim.TesseractOCR`; die Sprachdaten `deu`, `eng`, `osd` liegen in `.tessdata/` (nicht im Git). PyMuPDF bringt die Erkennung selbst mit und braucht nur diesen Ordner, die Tesseract-Installation dient zusätzlich der Kommandozeile.
- Was funktioniert hat: IAM-Buch mit `--force` neu erfasst: 199 von 200 Bildseiten erhalten Text (rund 1 s je Seite bei 300 dpi), mittlere Güte 0,962, Chunks von 352 auf 461. Die Anhänge mit den Implementierungsleitfäden sind damit durchsuchbar.
- Probleme und Lösung:
  - Dokumentierte Befunde bleiben getrennt: `pages_without_text` meint weiterhin „kein Textlayer“, neu sind `pages_ocr`, `ocr_quality` und `pages_ocr_low_quality` am Dokument. So bleibt sichtbar, was gelesen und was erkannt wurde.
  - Die Güte (Anteil Buchstaben und Ziffern an allen Zeichen) ist nur ein grobes Maß: Punktlinien im Inhaltsverzeichnis erzeugen Buchstabenmüll (z. B. „sccscczscc…“), der die Güte nicht senkt. Bessere Filter sind offen.
  - Die Sprachwahl `deu+eng` gilt für alle Dokumente; eine Spracherkennung je Dokument fehlt noch.
  - `--force` löscht die Chunks samt Embeddings, die neuen Chunk-IDs verschieben sich; danach muss `kg embed` alles neu berechnen (rund 11 Minuten für 461 Chunks).
- Entscheidungen (mit Begründung): OCR läuft beim Einlesen und nicht als eigener Schritt, damit jeder Chunk dieselbe Herkunft und Seitenangabe hat; die Seitenzahlen bleiben unverändert. Abbildungen werden getrennt als Schritt 1.6c behandelt (KONZEPT.md Kap. 14 Nr. 6), weil OCR Diagramminhalt nicht versteht.
- Finale Parameter: 300 dpi, Sprachen `deu+eng`, Mindestgüte 0,6.
- Aufwand: eine Sitzung, keine API-Kosten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Ob gescannte Dokumente per OCR gelesen werden und mit welchen Sprachen; Tesseract und Sprachdaten einmal je Rechner installieren.
- Was automatisch laufen kann: Erkennung der Bildseiten, OCR, Gütewert und Bericht am Ende von `kg ingest`.


## [07.11.2026] Schritt 1.6 – Literatur einlesen (Ordner `Literatur`), Protokoll, Word/PowerPoint

- Was getan: Alle PDF in `Literatur` mit OCR eingelesen, danach Word (`.docx`) und PowerPoint (`.pptx`) als weitere Formate. Jeder Lauf schreibt ein Protokoll nach `reports/ingest-<Zeit>.md` und `.jsonl` (nicht im Git, enthält Dateinamen): Fehler, Duplikate, nicht gelesene Dateien, Seiten ohne Text, OCR mit niedriger Güte, verworfene Chunks und Randblöcke, übersprungene bekannte Dateien.
- Zahlen: PDF 1.397 neu erfasst (107.340 Chunks, 138.400 Seiten, davon 7.116 ohne Textlayer), 97 Duplikate, 0 Fehler, rund 1,5 Stunden. Office: 250 Dateien neu (23.187 Chunks), 132 Duplikate (meist .docx und PDF desselben Dokuments), 0 Fehler. Embedding: rund 1,3 s je Chunk, etwa 29 Stunden für den Rest.
- Probleme und Lösung:
  - Randfilter entfernte echten Text (Überschriften, Satzenden am Seitenrand), das zeigte erst das Protokoll. Jetzt wird ein Randblock nur entfernt, wenn er Seitenzahl oder Interpunktion ist oder sich ohne Ziffern auf mindestens `margin_min_repeats` Seiten wiederholt.
  - Dateinamen mit zerlegten Umlauten brachen die Ausgabe in der Windows-Konsole ab; Ausgabe jetzt UTF-8.
  - Ein PDF mit kaputter Schriftkodierung lieferte Zeichensalat mit NUL-Zeichen; Ollama antwortete mit 413, der ganze Embedding-Lauf brach ab. Jetzt zählen Blöcke mit NUL als nicht lesbar (OCR springt ein), NUL wird vor dem Senden entfernt, und ein defekter Chunk wird einzeln isoliert und mit `embedding_error` markiert, statt den Lauf zu beenden. Salat ohne NUL wird weiterhin nicht erkannt.
  - Eine `.pptx` war in Wirklichkeit ein PDF; das Format wird am Dateikopf erkannt, nicht an der Endung. Zwei `.docx` hatten beschädigte Bilder im Archiv; sie werden ohne diese Teile gelesen.
- Entscheidungen (mit Begründung): Word hat keine gedruckte Seite; Beleg ist Überschriftenpfad plus „Abschn. n“ (oberste Überschriftenebene mit mindestens drei Vorkommen), bei PowerPoint die Folie. Tabellen zeilenweise mit wiederholter Kopfzeile. Zu kurze Chunk-Reste werden an den vorherigen Chunk desselben Abschnitts gehängt statt verworfen. `.doc`, `.ppt` (Legacy) und Excel bleiben draußen und werden im Protokoll gezählt; Excel-Kontrollkataloge eignen sich später als Struktur (Knoten statt Text), nicht als Fließtext.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Welche Dateitypen einbezogen werden (Office, Excel) und ob ein Beleg „Abschn. n“ statt Seite genügt; das Protokoll nach dem ersten Lauf ansehen, bevor der ganze Bestand läuft.
- Was automatisch laufen kann: Einlesen, OCR, Duplikaterkennung, Protokoll, Embedding (fortsetzbar).
- Offen: OCR-Salat und zerstörte Tabellen (Güte erkennt Punktlinien nicht) für Schritt 1.6c und den Prüfer (1.8); Spracherkennung je Dokument; Durchsatz des Embeddings (Batchgröße/Parallelität in Ollama nicht getestet).

## [17.11.2026] Schritt 1.6a – Ontologie v0.1 (O3–O6)

- Was getan: Typen (O3), Beziehungen (O4) und Typregeln (O5) im Dialog mit Mirko festgelegt, danach drei Probeextraktionen (O6) an echten Seiten (IAM-Buch, NIST SP 800-53, 800-162, 800-63B, 800-116) gegen die 15 Kompetenzfragen. Ergebnis: `ontology/core.yaml` (10 Typen, 17 Beziehungen) und `ontology/iam.yaml` (5 Typen, 6 Beziehungen), Gesamtfreigabe am 17.11.2026.
- Was funktioniert hat: Zwei Durchläufe vorab zeigten die größten Lücken früh (fehlende Beziehungen `REFERENCES`, `EQUIVALENT_TO` mit Stärke, `SUPPORTS` von Component). Der dritte schloss Threat und `COUNTERS`/`CONTRADICTS` ab. Antwort je Frage: 6 von 15 voll, 9 teilweise, keine unbeantwortbar.
- Probleme und Lösung:
  - Tabellen in Standards (Mapping-Tabellen, Bedrohung/Maßnahme) werden beim Einlesen zerlegt; Beziehungen daraus sind geraten. Vorerst niedrige `confidence` und besondere Prüfung, Lösung in Schritt 1.6c.
  - Verbindungen über mehrere Quellen (K5, `SATISFIES`) entstehen bei Extraktion je Chunk nicht; Zusammenführung bleibt „erst bei Bedarf“ (Beobachtung in 1.7/1.8).
  - Drei Beziehungen (`SATISFIES`, `ENFORCES`, `INCLUDES_CONTROL`) kamen in keiner Probe vor, `THREATENS` kaum. Sie bleiben und werden in 1.7 an passenden Kapiteln geprüft.
- Entscheidungen (mit Begründung): Hauptname englisch, Aliasse in beiden Sprachen (Quellen in DE und EN fallen auf denselben Knoten). Produkte nur als eigene Component, wenn die Quelle sie selbst behandelt (sonst viele Knoten). Methoden vorerst als Concept. Nur benannte Controls (Allgemeines als `note`). Gleiche Sache anders benannt = `EQUIVALENT_TO`, gleicher Name andere Bedeutung = `CONTRADICTS`.
- Finale Parameter: 15 Typen (über der Faustregel 8–12, bewusst), 23 Beziehungen; Prüfung auf Streichung erst nach Kalibrierung 1.7.
- Aufwand: mehrere Sitzungen, keine API-Kosten (Probeextraktion von Hand mit der Suche über den MCP).
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Kompetenzfragen (O1) und Begriffsliste (O2) neu; Typen und Beziehungen nur um das Neue erweitern; Grenzfälle (Control gegen Process, Risk gegen Threat, Produkt gegen Component) bewusst festlegen; Probeseiten auswählen oder bestätigen und das Ergebnis freigeben.
- Was automatisch laufen kann: Begriffssammlung aus Inhaltsverzeichnis und Glossar, Entwurf von Typen und Regeln, Suche nach Probeseiten, Auswertung gegen die Kompetenzfragen.
- Offen: Einarbeitung der Ergänzung 01 in `KONZEPT.md`; Ontologie-Prüfung (O7) nach der Kalibrierung 1.7.

## [29.11.2026] Schritt 1.6b – Provider-Abstraktion und Scout-Modell

- Was getan: `src/kg/llm/` mit Adaptern für Anthropic, OpenAI und Ollama (dünne Schicht über `httpx`, keine neuen Abhängigkeiten), einheitliche Schnittstelle `generate(prompt, schema, ...)` mit strukturierter Ausgabe, Wiederholung bei 429/5xx, Token- und Kostenerfassung. Befehl `llm-test`. Scout-Kandidaten an 48 von Mirko gelabelten Chunks verglichen (`scripts/scout_sample.py`, `scripts/scout_compare.py`, Bericht in `reports/`).
- Was funktioniert hat: Alle drei Adapter mit Testaufruf (Haiku, Sonnet, `gpt-5.4-mini`, drei lokale Modelle), keine ungültige Ausgabe bei 48 Chunks und vier Modellen. Anthropic über Tool Use, OpenAI über JSON-Schema, Ollama über `format`.
- Probleme und Lösung:
  - Neuere Claude-Modelle lehnen `temperature` und erzwungenes `tool_choice` ab (HTTP 400). Der Adapter lässt `temperature` weg und fällt bei der Ablehnung auf `tool_choice: auto` zurück.
  - Qwen3 „denkt“ standardmäßig (172 Token für eine triviale Antwort); `think: false` über `llm.local_think`.
  - Lokal ist zu langsam: 7–12 s je Chunk bei 4 GB VRAM, für 203.000 Chunks wären das Wochen.
- Entscheidung (Mirko, 29.11.2026): Scout ist Claude Haiku 5.5, Eskalation Sonnet 5.5, ohne lokales Modell. Begründung: Haiku 1,3 s je Chunk, geschätzt rund 12 US-Cent je 1.000 Chunks (rund 25 US-Dollar für alle; Schätzung aus der Chunk-Länge, nicht gemessen). Budget 30 je Lauf.
- Aufwand: eine Sitzung; Vergleichsläufe unter 1 US-Cent.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Themenbeschreibung (`topics/<thema>.yaml`, zweisprachig oder englisch), rund 50 Chunks als ja/grenz/nein labeln (die Grauzone ist die eigentliche Arbeit), Budget je Lauf, Preise der Modelle prüfen und in `llm.pricing` eintragen.
- Was automatisch laufen kann: Ziehen der Stichprobe, Vergleich der Kandidaten, Bericht.
- Offen: Schwellwerte `scout.similarity_in/out` (1.7); Batch-API (50 % günstiger, asynchron) vor dem Massenlauf; Prompt-Caching erst beim Extraktor; Preise in `llm.pricing`; Preise des Prüfers (OpenAI `gpt-5.5`, entschieden 29.11.2026, als zweite Meinung von einem anderen Anbieter als der Extraktor) in `llm.pricing`.

## [29.11.2026] Schritt 1.6c – Abbildungen beschreiben (Zwischenstand)

- Was getan: `src/kg/figures/` findet Bildunterschriften im Textlayer, sammelt Verweise im Fließtext, rendert die Seite und lässt ein Vision-Modell eine strukturierte Beschreibung erzeugen (Typ, Thema, Aussage, Elemente, Zusammenhänge, `confidence`, Beleg). Prompt `prompts/figure.md` Version 0.3. Probelauf `scripts/figure_probe.py` schreibt nichts in den Graphen.
- Was funktioniert hat: Figure 2.1 und 3.5 (Sonnet und Haiku) von Mirko als „brauchbar gut“ bewertet. Zweiter Lauf mit Haiku über 8 verschiedene Abbildungen: alle mit gefüllter Elementliste, durchgehend in der Sprache der Unterschrift. Geschätzt rund 0,06 US-Cent je Abbildung mit Haiku gegenüber rund 1,2 US-Cent mit Sonnet (aus gemessenen Token und Listenpreisen, Preise noch nicht in `llm.pricing`).
- Probleme und Lösung:
  - Sonnet ließ die Elementliste leer, Haiku mischte einen deutschen Satz unter englische Zusammenhänge. Beides Prompt-Fehler: `elements` Pflichtfeld, Sprachregel ausnahmslos (Version 0.2).
  - Der Finder lieferte im IAM-Buch 196 statt 140 Treffer: Fließtext-Sätze, die mit „Figure x.y“ beginnen, und „(Continued)“-Seiten als eigene Abbildungen. Jetzt: Großbuchstabe nach der Nummer, Fortsetzungsseiten an die Hauptabbildung (höchstens 3), bei doppelter Nummer gewinnt die Zeile mit Punkt am Ende.
  - Nicht erkannt werden Abbildungen ohne „Figure“-Unterschrift im Textlayer (reine Bildseiten, andere Beschriftung); eine Stichprobe darauf steht aus.
- Entscheidung (Mirko, 29.11.2026): Haiku als Standard für Abbildungen. Sonnet hat in den zwei Proben die Zusammenhänge etwas tiefer erfasst (Wirkung der Elemente aus dem Fließtext); es bleibt als Eskalation für schwierige Fälle denkbar, ausgelöst besser über Kontext-Score oder Typ als über `confidence`, die bei beiden Modellen eng beieinander lag (0,85 gegen 0,90).
- Aufwand: eine Sitzung; Kosten der Proben unter 5 US-Cent.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Modell und Kostenobergrenze für Abbildungen; ob Abbildungen überhaupt ausgewertet werden (viele Tabellen und Diagramme tragen die Kernaussage); Stichprobe prüfen.
- Was automatisch laufen kann: Finden der Abbildungen, Rendern, Beschreiben, Qualitätsscore, Kostenhochrechnung mit `--dry-run`.
- Offen (deshalb Status `[~]`): Speicherung als `Figure`-Knoten mit durchsuchbarem Chunk und Embedding (neuer Knotentyp, braucht Mirkos Freigabe); Befehl `kg figures` mit `--dry-run`; Tabellen aus Standards (Befund aus 1.6a) damit prüfen; Kostenhochrechnung mit echten Preisen aus `llm.pricing`.

- Nachtrag Speicherung (29.11.2026): `kg figures` legt je Abbildung `Figure` (Dokumentebene, nicht in `core.yaml`) und einen Chunk mit `kind: figure` an (`HAS_FIGURE`, `DESCRIBED_BY`, `PART_OF`, `CREATED_IN`); Zustand in Neo4j, erledigt = gleiche `prompt_version`. Schutz: ohne Budget kein Lauf, ohne Preise höchstens `figures.unpriced_limit` Abbildungen, Abbruch nach 5 Fehlern in Folge. Ein Tokenlimit von 1.500 schnitt Figure 1.4 ab (jetzt `figures.max_output_tokens: 3000`). Probelauf IAM-Buch: 140 Abbildungen, rund 0,54 Mio. Token ein und 0,13 Mio. aus (etwa 12 US-Cent mit Haiku). Status bleibt `[~]` bis zur Stichprobe durch Mirko.

## [29.11.2026] Schritt 1.6c – Abbildungen beschreiben (abgenommen)

- Was getan: Speicherung und Befehl `kg figures`. Je Abbildung ein `Figure`-Knoten (Dokumentebene, nicht in `core.yaml`) und ein Chunk mit `kind: figure` (`HAS_FIGURE`, `DESCRIBED_BY`, `PART_OF`, `CREATED_IN`). Zustand in Neo4j: erledigt heißt gleiche `prompt_version`. Schutz: ohne Budget kein Lauf, ohne Preise höchstens 20 Abbildungen, Abbruch nach 5 Fehlern in Folge. Preise in `llm.pricing` eingetragen (Haiku, Sonnet, gpt-5.5; USD).
- Was funktioniert hat: Alle 140 Abbildungen des IAM-Buchs, keine Fehler, 0,14 USD gesamt (0,54 Mio. Token ein, 0,14 Mio. aus bei den 127 des Hauptlaufs). Stichprobe gegen die Buchseiten (Figure 1.2, 1.3, 1.5, 3.3 sowie 4.6, 8.9, 14.1, 16.21): inhaltlich in Ordnung. Suche findet Abbildungen wie normale Chunks.
- Probleme und Lösung:
  - Tabellen waren als flache Zellenliste erfasst, die Zuordnung Zeile zu Wert ging verloren. Prompt 0.4: Spaltenköpfe und Zeilenbezeichnungen als `elements`, je Zeile ein Satz in `relations`.
  - Ein Tokenlimit von 1.500 schnitt Figure 1.4 ab; jetzt `figures.max_output_tokens: 5000`.
  - Beim Neubeschreiben blieb das alte Embedding am Chunk; jetzt wird es beim Schreiben entfernt.
  - Das „�“ in Ausgaben kam nur von eigenen Hilfsskripten ohne UTF-8 (`python -X utf8`); die Daten und die `kg`-Befehle sind in Ordnung.
- Entscheidung (Mirko, 29.11.2026): neuer Knotentyp `Figure` freigegeben, Haiku als Standard, Prompt-Verbesserung für Tabellen.
- Aufwand: eine Sitzung für die Speicherung, eine für Stichprobe und Prompt 0.4.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: ob Abbildungen ausgewertet werden, Modell und Kostenobergrenze, Stichprobe gegen die Seiten prüfen (Tabellen besonders).
- Was automatisch laufen kann: Finden, Rendern, Beschreiben, Schreiben, Embedding, Kostenhochrechnung mit `--dry-run`.
- Offen: Massenlauf über `Bücher` und `Literatur` (vorher Batch-API und `--dry-run`); Abbildungen ohne „Figure x“-Unterschrift werden nicht gefunden, Test an anderen Büchern steht aus; ein bis zwei Prüfer-Aufrufe (gpt-5.5) für Abbildungen sind nicht umgesetzt.

## [07.12.2026] Schritt 1.7 – Thema IAM anlegen, Scout (abgenommen)

- Was getan: Thema `iam` mit 16 Unterthemen-Anfragen, Abgrenzung und Few-Shot-Beispielen (`topics/iam.yaml`); `kg scout` mit `--calibrate`, `--label`, `--train`, `--dry-run`, `--limit`. Stufe 1 lokal: Score eines Chunks ist die höchste Ähnlichkeit zu den Anfragen. Darunter 0,48 ist irrelevant (63.389 Chunks). Dazwischen ein trainierter Vorfilter (logistische Regression auf Embedding und Score, aus 1.487 Haiku-Urteilen, AUC 0,96) und für die Grauzone Haiku 5.5 (Prompt `prompts/scout.md` v0.4). Beurteilt wurden 33.307 von 141.299 Chunks der Grauzone: ja 11.606, grenz 10.053, nein 11.648. Nur `ja` wird `WorkItem` für die Extraktion.
- Was funktioniert hat: Der trainierte Vorfilter trennt viel besser als der reine Ähnlichkeitswert (AUC 0,96 gegen 0,83) und sparte rund drei Viertel der Aufrufe (etwa 107.000 Chunks). Der Dokumentanteil (wie viele Chunks eines Buchs über dem Schwellwert liegen) brachte nichts. Begründung vor das Urteil zu setzen und Gegenbeispiele in den Prompt zu nehmen (Hinweise aus promptingguide.ai/de) verbesserte die Übereinstimmung mit Mirkos Urteil von 14 auf 22 von 30. Stichprobe 3 am Endergebnis: 17 von 20 `ja` bestätigt, 19 von 20 mit `grenz`.
- Probleme und Lösung:
  - Der Ähnlichkeitswert allein trennt zu schwach. Bei 0,50 bis 0,58 liegen rund 90.000 Chunks, von denen Haiku 12 bis 28 % als `ja` sieht. Ein fester Schwellwert wäre unbrauchbar gewesen (die automatische Schwellenwahl der Kalibrierung schlug 0,44 und 0,8 vor, Grauzone 189.000). Lösung: trainierter Vorfilter.
  - Die Bibliothek enthält viel Nachbarschaft (Sicherheit, Risiko, Revision, SAP-Migration, Programmierung). Der erste Prompt war zu großzügig (22.000 `ja` hochgerechnet); Gegenbeispiele senkten es auf etwa 13.000.
  - Die Abgrenzung zu Produktkonfiguration kippte in beide Richtungen. Mirko zählt SAP-Berechtigungskonzepte (Berechtigungsobjekte, kritische Privilegien, Kennwortrichtlinien in HANA) zu IAM, Betriebssystem- und Geräte-Härtung (CIS-Benchmarks, Oracle-Härtung, Ordnerfreigaben) nicht. v0.3 schloss Produktkonfiguration pauschal aus und verlor die SAP-Chunks, v0.4 nimmt sie auf. Dafür stieg die Zahl `ja` von 4.226 auf 11.606; die Genauigkeit sank von 68 % auf etwa 58 % (strikt), die Wiederfindung stieg von 68 % auf 86 %. Das wiegt für die Extraktion schwerer, weil der Prüfer falsche `ja` aussortiert, übersehene aber verloren sind.
  - Die Eskalation von `grenz` an Sonnet kostete rund 80 % der Probelaufkosten und machte aus 99 `grenz` nur 4 `ja`. Abgeschaltet.
  - Die Kostenschätzung des Probelaufs lag zuerst um den Faktor 3 zu niedrig (3,5 Zeichen je Token angenommen, gemessen rund 2; Beispiele im Prompt nicht eingerechnet). Jetzt aus echten Messwerten, Konfiguration `est_chars_per_token`, `est_output_tokens`. Der Vollauf kostete 19,01 USD gegen 14,4 geschätzt, weil die Ausgabe etwa 15 % länger war.
  - Antwortlimit von 300 Token schnitt etwa 3 % der Begründungen ab (jetzt `max_output_tokens: 600`); etwa 1 % der Antworten kamen als Pseudo-XML statt JSON, ein zweiter Versuch genügt (verbleibend 16 Chunks).
  - Mirkos Maßstab ist nicht überall konsistent (z. B. Inhaltsverzeichnis von NIST SP 800-63B einmal `ja`, einmal `nein`); Stichproben müssen deshalb als Richtwert gelten, nicht als Wahrheit.
- Entscheidung (Mirko, 06./07.12.2026): `ja` zählt für die Extraktion, `grenz` nicht; Weg „trainierter Vorfilter“ statt fester Schwelle; Prompt v0.4 mit SAP-Berechtigungen als `ja`; alles neu beurteilen statt nur `grenz`.
- Aufwand: mehrere Sitzungen (Kalibrierung, Vorfilter, drei Stichproben, drei Vollläufe von 5 bis 19 USD und 0,5 bis 2 Stunden). Gesamtkosten Scout rund 45 USD, davon zwei Vollläufe mit verworfenen Prompt-Versionen.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: die Unterthemen als Anfragen; die Abgrenzung (was zählt dazu, was nur nebenan, mit Gegenbeispielen aus der eigenen Bibliothek); ob `grenz` in die Extraktion geht; Prompt-Fassung anhand einer Stichprobe von mindestens 30 Zuordnungen abnehmen, am besten vor dem Vollauf mit einer kleinen Probe (Zielwert: mindestens 70 % der `ja` bestätigt); die Kostenobergrenze.
- Was automatisch laufen kann: Ähnlichkeitsscore und Zonen, Zielurteile für den Vorfilter (`--label`), Training mit Kreuzvalidierung (`--train`), Kostenhochrechnung (`--dry-run`), Beurteilung der Grauzone, Wiederholung, Schreiben der Zuordnungen mit `confirmed: false`. Der Ablauf ist fortsetzbar.
- Offen: 10.053 `grenz` könnten über `include_borderline` nachgezogen werden (die Hochrechnung aus Stichprobe 3 legt nahe, dass dort viele `ja` nach Mirkos Maßstab liegen); die Entscheidung folgt nach dem Probelauf der Extraktion (1.8). Die `WorkItem` für `grenz` müssen dann aus den vorhandenen `TAGGED`-Kanten nachträglich erzeugt werden (bisher nur beim Zuordnen). Die 107.976 vom Vorfilter aussortierten Chunks sind nicht einzeln gespeichert; bei neuer Literatur läuft die Beurteilung nur für noch nicht zugeordnete Chunks. Die Mirko-Urteile aus drei Stichproben (Schlüssel in `reports/`, nicht im Git) wären eine brauchbare Grundlage für einen Prüfdatensatz.

## [10.12.2026] Schritt 1.8 – Extraktor und Prüfer, Probelauf mit einem Kapitel (abgenommen)

- Was getan: `kg extract` mit Extraktor (Claude Sonnet 5.5) und Prüfer eines anderen Anbieters (OpenAI gpt-5.5), regelbasierte Prüfung vor dem Schreiben (unbekannter Typ, falsche Richtung, Zitat nicht im Text oder länger als 25 Wörter), Provenance an jeder Erwähnung und Beziehung, Rücknahme je Lauf (`--undo`), Sichtungsblatt je Lauf. Vorab `kg backup` und `kg restore`. Probelauf mit Kapitel 14 „Access Review and Certification“ (24 Chunks, jeder geprüft).
- Was funktioniert hat: Die Zitatpflicht lässt sich ohne Modell prüfen und fängt erfundene oder umformulierte Belege ab. Die Vorschläge des Extraktors (`ontology_proposals`) zeigten die Lücke in der Ontologie direkt. Die Sichtung je Chunk mit Text, Aussagen und Prüfurteil reichte für die Abnahme; die 3 `needs_human` hielt Mirko für richtig erkannt.
- Probleme und Lösung:
  - Erster Lauf: nur 4 von 24 Chunks bestanden, 19 `needs_human`. Zwei Ursachen: Die Ontologie v0.1 hatte keinen Platz für Prozessschritte, und das Urteil `fail` hing auch an fehlenden Aussagen, also an Vollständigkeit; der Prüfer widersprach sich dabei zwischen erstem und zweitem Versuch. Lösung: Ontologie v0.2 (`ProcessStep`, `USES_INPUT`, `TRIGGERED_BY`) und Bestehensregel nur nach Anteil richtiger Aussagen. Zweiter Lauf: 21 von 24, 87 % in Ordnung (vorher 82 %), 4 statt rund 20 Ontologie-Vorschläge. Weil sich Ontologie, Prompts und Regel gleichzeitig geändert haben, lässt sich der Anteil jeder Änderung nicht trennen.
  - Eine leere Prüfer-Antwort (Tokenlimit 3.000, vermutlich durch das Nachdenken des Modells aufgebraucht) zählte als Fehler. Limit jetzt 8.000; ohne brauchbare Antwort gilt ein erster Versuch als ungeprüft.
  - Parallele Aufrufe an Sonnet scheiterten an einem Wettlauf im Anthropic-Adapter (Werkzeugwahl). Behoben.
  - Nach einem Probelauf stehen die `WorkItem` auf `done` oder `needs_human`; ein erneuter Lauf überspringt sie. Für einen Vergleich vorher mit `--undo` zurücknehmen.
- Kosten: Probeläufe zusammen rund 6 USD. Hochrechnung für 11.606 WorkItems bei 20 % Prüfstichprobe rund 350 bis 400 USD (aus einem Kapitel, entsprechend unsicher); der Prüfer ist je Chunk etwa dreimal so teuer wie der Extraktor.
- Entscheidung (Mirko, 10.12.2026): Ontologie v0.2 freigegeben; Ergebnis des Probelaufs abgenommen.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: das Probekapitel (typisch für das Thema); Ontologie-Änderungen aus den Vorschlägen; die Abnahme anhand der Sichtung; Anbieter des Prüfers und Stichprobenanteil im Massenlauf.
- Was automatisch laufen kann: Extraktion, Regelprüfung, Prüfer mit Nacharbeit, Kostenhochrechnung, Protokoll und Sichtungsblatt, Rücknahme.
- Offen: Im Probelauf entstand nur eine `MITIGATES`-Beziehung; an einem Kapitel mit Risiken und Kontrollen prüfen, bevor der Massenlauf startet. Entitäten werden bisher nur bei gleichem Typ und Namen zusammengeführt. Der Umgang mit `needs_human` im Massenlauf ist festzulegen.
- Nachtrag (10.12.2026), zweites Kapitel (15, Privileged Access Management): Mit Prompt 0.2 trugen bei 22 von 31 beanstandeten Beziehungen die Zitate die Aussage nicht, vor allem bei Listen (Prozessname im Einleitungssatz, Schritt darunter). Prompt 0.3 verlangt, dass das Zitat beide Enden zeigt, notfalls mit „…“. Vergleich desselben Kapitels: Beziehungen 27 auf 42, Aussagen in Ordnung 83 % auf 91 %, `needs_human` 2 auf 0. Offen bleibt, dass dasselbe Risiko unter mehreren Namen angelegt wird.

## [25.12.2026] Ontologie v0.3 – Kern themenneutral (Nachtrag zu 1.8)

- Was getan: Mirko fiel auf, dass der Kern zu stark auf IAM ausgerichtet war. Aufgeteilt in `core.yaml` (8 Typen, 13 Beziehungen), `security.yaml` (Control, Risk, Threat, 6 Beziehungen, Extraktor-Hinweise zu Control) und `iam.yaml` (`extends: security`). Der Loader kennt jetzt `type_additions` (Beispiele für Typen früherer Module) und `extraction_notes` (Hinweise im Prompt). Prompts `extract.md` 0.4 und `review.md` 0.3 ohne IAM-Beispiele.
- Was funktioniert hat: Die Aufteilung ist verlustfrei (Typen, Richtungen, Beispiele gegen v0.2 geprüft), ein Test stellt sicher, dass der Kern allein weder Control noch Threat noch Risk nennt. Der Graph und seine Labels blieben unverändert.
- Probleme und Lösung: `RESPONSIBLE_FOR` zeigte im Kern auf Control; im Kern nur noch auf Process, das Sicherheitsmodul überschreibt es. Die Control-Regeln standen im Extraktor-Prompt; sie wanderten in `extraction_notes` des Sicherheitsmoduls.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: ob das Thema Schutz und Risiko behandelt (dann `extends: security`) oder nicht (dann `extends: core`); die eigenen Typen und Beziehungen.
- Was automatisch laufen kann: Laden der Modulkette, Prompt-Erzeugung, Prüfung der Richtungen.
- Offen: Der Prompt-Wechsel verändert den Text der Extraktion leicht; vor dem Massenlauf (1.9) an einem Kapitel gegen die alten Läufe prüfen.

## [25.12.2026] Schritt 1.9 (Teil) – Entitäten zusammenführen mit SAME_AS

- Was getan: `kg resolve` (Kandidaten per Namensähnlichkeit), `kg resolve-judge` (Modellurteil gegen die Urteile der Fachperson) und `kg resolve-apply` (schreibt `SAME_AS`). Eine Regel ohne Modell stuft Namen mit verschiedenen Zahlen als verschieden ein. Das Modell urteilt `same`, `different` oder `unsure`; nur `same` wird geschrieben, `unsure` landet im Bericht zur Entscheidung. Nichts wird verschmolzen oder gelöscht, `SAME_AS` ist rücknehmbar.
- Was funktioniert hat: Bei 18 gewerteten Paaren stimmte das Modell in 10 überein, ohne eine falsche Zusammenführung (6 verpasst, 2 unsicher). Der Lauf über alle 24 Paare kostete 0,06 USD: 9 gleich, 11 verschieden, 4 unsicher.
- Probleme und Lösung: Die Urteile der Fachperson waren nicht verlässlich (alle 24 Paare als gleich angekreuzt, auch Stufen wie Level 1 und Level 2, mit denen sie nichts anfangen konnte). Der Prompt wurde deshalb nicht an diesen Kreuzen ausgerichtet, sondern bewusst vorsichtig gehalten. Ein leerer Wert bei `--undo` startete versehentlich einen normalen Lauf; seitdem ist er ein Fehler.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: die unsicheren Paare; ob Stufen und Unterbegriffe getrennt bleiben (Voreinstellung: ja).
- Was automatisch laufen kann: Kandidatenbildung, Zahlenregel, Modellurteil, Schreiben und Rücknahme.
- Offen: Lesen über `SAME_AS` (Suche und MCP-Server fassen verknüpfte Entitäten noch nicht zusammen); Fundstellen mehrerer Entitäten sollen in einer Antwort erscheinen.

## [25.12.2026] Prompt-Vergleich nach Ontologie v0.3 (Kapitel 15, Schritt 1.9 Vorbereitung)

- Was getan: Kapitel 15 des IAM-Buchs (23 Chunks) mit den neuen Prompts (extract 0.4, review 0.3) und der aufgeteilten Ontologie neu extrahiert, gegen den abgenommenen Lauf mit Prompt 0.3 und Ontologie v0.2. Vier Läufe, zusammen rund 3,3 USD; die alten Läufe wurden vorher mit `--undo` zurückgenommen.
- Ergebnis (Kapitel 15): Alt (0.3, alles geprüft): 120 Entitäten, 42 Beziehungen, 91 % der Aussagen in Ordnung, 0 `needs_human`. Neu (0.4, alles geprüft): 106 Entitäten, 33 Beziehungen, 88 % in Ordnung, 2 `needs_human`. Mit 20 % Prüfstichprobe lieferte 0.4 zweimal 90 bis 95 Entitäten und 28 bis 30 Beziehungen (Streuung klein); der alte Prompt 0.3 auf der neuen Ontologie 107 und 36.
- Deutung: Die Aufteilung kostet etwas Ausbeute (rund 12 % Entitäten, 21 % Beziehungen), die Qualität liegt innerhalb der Streuung. Ursachen vermutlich je etwa zur Hälfte der gekürzte Prompt und der Ontologietext (die Kernbeispiele stammten teils aus der Psychotherapie und passten nicht zu IAM; Entscheidung Mirko 25.12.2026: Ausbeute hinnehmen, Kernbeispiele durch fachneutrale ersetzt, nicht erneut gemessen). Die Abnahme des Schritts 1.8 gilt weiter, der Wert ist aber nicht besser als zuvor.
- Lehre: Jede Änderung an Prompt oder Ontologietext verändert die Ausbeute messbar; vor dem Massenlauf an einem Kapitel mit voller Prüfung vergleichen (`--review-all`), und der Vergleich ist nur mit gleicher Prüfquote aussagekräftig (20 % Stichprobe erzeugt weniger Neuextraktionen).
- Was automatisch laufen kann: der Vergleich (Rücknahme, Neulauf, Zählung). Was ein Nutzer entscheidet: ob die geringere Ausbeute hinnehmbar ist.

## [25.12.2026] Schritt 1.9 (Teil) – Batch-API und Kostenvergleich für den Massenlauf

- Was getan: `kg extract --batch` über die Batch-Schnittstellen von Anthropic (Extraktor) und OpenAI (Prüfer). Die Ablauflogik je Chunk blieb synchron; ein Koordinator sammelt die Aufrufe aller Chunks einer Gruppe, schickt je Anbieter einen Batch, wartet und weckt die Threads. Mehrstufige Abläufe (Extraktion, Prüfung, Neuextraktion mit Hinweis, zweite Prüfung) laufen so in Runden. `--dry-run [--batch] [--borderline]` rechnet die Kosten vor, `--promote-borderline` merkt `grenz`-Chunks als WorkItems vor.
- Was funktioniert hat: Test mit 10 Chunks und voller Prüfung in 4 Runden, rund 12 Minuten, beide Anbieter. Der Prompt-Cache wirkt auch im Batch (etwa 78 % der Systemprompt-Token als Cache-Treffer), der Rabatt von 50 % kommt also fast voll an. Die Schätzung liegt nach der Kalibrierung (Ausgabe-Token je Aufruf 800 statt 1.500 und 1.700) 13 % über der Messung (25 Chunks: geschätzt 0,69, gemessen 0,61 USD).
- Kostenvorschau Massenlauf (20 % Prüfstichprobe): nur `ja` (11.559 Chunks) einzeln 314 USD, im Batch 157 bis 213 USD (mit Cache wie einzeln bis ganz ohne Cache); `ja` plus `grenz` (21.612 Chunks) einzeln 588 USD, im Batch 294 bis 399 USD. Aus den gemessenen Läufen ergeben sich 0,019 bis 0,024 USD je Chunk einzeln.
- Probleme und Lösung: Die Anthropic-Batch-Anfragen brauchen vorab die Klärung, ob das Modell ein erzwungenes `tool_choice` annimmt; eine kleine Probeanfrage vor dem Batch löst das. Die Kosten im Lauf rechnen den Batch-Faktor 0,5 ein. Der Budgetwert `max_eur_per_run` (30) wird nach jeder Gruppe geprüft und stoppt den Lauf (fortsetzbar).
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Budget je Lauf, ob Grenzfälle mit in die Extraktion gehen, Wartezeit gegen Preis (Batch dauert Minuten bis Stunden).
- Was automatisch laufen kann: Kostenvorschau, Batch-Einreichung, Warten, Schreiben je Gruppe, Rücknahme mit `--undo`.
- Offen: Entscheidung zu `grenz` und `max_eur_per_run`; ein Absturz während eines Batches verliert nur die laufende Gruppe (die Batches laufen beim Anbieter weiter, die WorkItems bleiben `scouted`).

## [26.12.2026] Schritt 1.9 abgenommen – Massenlauf IAM

- Was getan: Graph gesichert (`kg backup`), Probe mit 600 Chunks im Batch, danach der Massenlauf über die restlichen 10.924 `ja`-Chunks (Gruppen zu 1.000, `budget.max_eur_per_run` 250). Laufzeit am 25.12.2026 rund 4,5 Stunden (46 Runden über beide Anbieter), losgelöst vom Terminal gestartet.
- Ergebnis: Lauf 10.673 fertig, 248 `needs_human`, 3 Fehler; Aussagen in Ordnung 13.317 von 15.234 (87 %); 32.441 Entitäten, 11.077 Beziehungen; 131,58 USD. Mit Probe und Test im Graphen: 11.332 WorkItems `done`, 271 `needs_human`, 3 `scouted`; 34.215 Entitäten, 11.658 Beziehungen, 138,81 USD (0,012 USD je Chunk). Die Hochrechnung (148 USD mit Cache) war leicht zu hoch.
- Probleme und Lösung: Drei Chunks (Werkzeug-Ausgaben und Hashes aus einem Hacking-Buch) liefern auch beim zweiten Versuch „Keine Tool-Antwort“; sie bleiben `scouted` und sind eine bekannte Ausnahme, kein Hindernis. Der Cache im Batch ist nur 5 Minuten gültig; dafür gibt es jetzt `llm.cache_ttl` (`"1h"`), im Massenlauf selbst noch nicht wirksam, weil der Prozess nicht neu gestartet wurde. Die Trefferquote wird im `Run`-Knoten nicht gespeichert, sie ließ sich im Massenlauf nicht messen.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Budget je Lauf; ob `grenz`-Chunks nachgezogen werden; welche Ontologie-Vorschläge übernommen werden (hier vor allem SAP-Prüfleitfaden: Berechtigungsobjekte, Konfigurationsparameter, Kontrollziele/Prüfschritte; CISSP: Authentifizierungsverfahren, Sicherheitsmodelle).
- Was automatisch laufen kann: Sicherung, Kostenvorschau, der gesamte Batch-Lauf mit Fortsetzung, Protokoll, Rücknahme je Lauf.
- Offen: Ontologie-Entscheidung; `grenz` nachziehen; die 271 `needs_human` sichten (`--retry-human`); Lesen über `SAME_AS`; Zusammenführung über die ganze Extraktion (bisher nur an 9 Paaren geübt).

## [26.12.2026] Schritt 1.10 – Erfahrungen ausgewertet, Vorlagen und Runbook (Abnahme offen)

- Was getan: Alle Einträge zu „selbst entscheiden“, „automatisch“, „finale Parameter“ und „Probleme“ in `docs/auswertung-erfahrungen.md` zusammengeführt (Eingabemasken, Steuerknöpfe, Standardwerte, wiederkehrende Probleme, Lücken). `topics/_vorlage.yaml` und neu `ontology/_vorlage.yaml` ausgefüllt, das Runbook auf den Stand des Massenlaufs gebracht (Vorlagen, Batch, Zusammenführung, Kosten).
- Was funktioniert hat: Ein Test (`tests/test_vorlagen.py`) stellt sicher, dass beide Vorlagen laden und mindestens alle Felder des Musters IAM enthalten; neue Felder im Muster fallen so auf.
- Befund: Die Entscheidungen konzentrieren sich auf Abgrenzung des Themas und Ontologie, alle übrigen sind Zahlen, Ordner und Schlüssel. Jeder Schritt hat Kostenvorschau und ist fortsetzbar, Rücknahme gibt es für Extraktion und Zusammenführung, nicht für den Scout.
- Offen: Probelauf mit einem echten zweiten Thema (erst dann ist „Prozess stabil“ bewiesen); Scout-Schwellen je Thema statt je Rechner; Cache-Trefferquote im `Run`-Knoten speichern; Lesen über `SAME_AS`.

## [26.12.2026] Zweites Thema Risikomanagement – Entwurf und Kalibrierung (Schritt 1.10)

- Was getan: Thema `risk` (ERM, IT-/Informations-/operationelles Risiko, FAIR, FAIR-CAM, TPRM) mit 20 Anfragen und Ontologie-Entwurf v0.1 (6 Typen, 8 Beziehungen, `extends: security`, Freigabe offen). Lokale Rechnung der Ähnlichkeit über alle 204.688 Chunks, Überlappung mit IAM, `kg scout --calibrate` (477 Chunks, 0,25 USD). Schwellen je Thema eingebaut (`scout:` in der Themendatei).
- Ergebnis: Überlappung mit den IAM-Extraktionen nur 3 bis 6 % der Kandidaten, ein Überspringen schon extrahierter Chunks lohnt nicht. Geschätzt rund 10.900 `ja` und 21.300 `grenz`. Unter Score 0,54 kein `ja` in der Stichprobe; `similarity_out` für das Thema 0,54 statt 0,48, Vorfilterbereich 0,54 bis 0,64.
- Probleme und Lösung: Eine Suchanfrage mit Doppelpunkt ohne Anführungszeichen las YAML als Eintrag und ließ das Embedding mit 400 scheitern; Anfragen mit „:“ in Anführungszeichen setzen. Die Schwellen aus IAM passten nicht (Grauzone 138.000 statt etwa 60.000 Chunks).
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Schwellen nach der Kalibrierung; eine Stichprobe von 30 Chunks beurteilen (Datei `reports/scout-stichprobe-risk.md`).
- Was automatisch laufen kann: Ähnlichkeitsverteilung, Überlappung, Kalibrierung, Stichprobe.

## [26.12.2026] Probekapitel Risikomanagement und Ontologie Kern 0.4 / Risikomodul 0.2 (Schritt 1.10)

- Was getan: Fünf Probekapitel (CRISC Kap. 4, Hubbard Teil II, FAIR-Buch, NIST SP 800-161 Kap. 2, EBA-Leitlinien; 183 Chunks, volle Prüfung, 13,10 USD). Scout-Vollauf Risikomanagement vorher: 14.874 `ja`, 14.415 `grenz`, 14.861 `nein`, 26,35 USD; Überlappung mit IAM 1,2 %, 8 % exakte Dubletten. Ontologie-Vorschlag nach den Proben von Mirko freigegeben und umgesetzt (Kern 0.4 mit sechs neuen oder erweiterten Beziehungen, Risikomodul 0.2), Proben mit `--undo` zurückgenommen und neu gelaufen.
- Was funktioniert hat: Der Scout fand 17 von 20 `ja` (Wiederfindung 85 % mit `grenz`) bei null falschen `ja` gegen Mirkos Stichprobe; `grenz` wird kaum erkannt (1 von 7).
- Probleme und Lösung: Erste Proben mit 18 % `needs_human` und 84 % in Ordnung; über 90 Vorschläge, fast alle zu fehlenden Beziehungen (Verantwortung eines Actors für Konzepte und Anforderungen, `DEFINED_IN` nur für Concept, Standard zu Standard, Anforderungen ohne Kennung, Einfluss von Kontrollen auf Metriken, Bestandteile). Hilfsmittel: Vorschlagsdokument `ontology/v0.4-vorschlag-kern-und-risiko.md` mit Beleg je Änderung. Der Dry-Run von `kg scout` verlangt zuerst einen Vorfilter; Schwellen aus IAM passten nicht (Haiku findet unter Score 0,54 kein `ja`, Mirko schon bei 0,516), deshalb Abgrenzung nach seiner Stichprobe angepasst.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: die Ontologie-Vorschläge der Proben (Beziehungen wichtiger als neue Typen), die Stichprobe von mindestens 30 Chunks (Haiku ist strenger als die Fachperson), ob `grenz` mitläuft (hier etwa 15 % mehr `ja`).
- Was automatisch laufen kann: Ähnlichkeitsverteilung und Überlappung (lokal), Kalibrierung, Vorfilter, Scout, Probeläufe, Zurücknahme und Neulauf.
- Lehre: Eine Ontologie wird an Proben aus verschiedenen Quellenarten (Lehrbuch, Methodenbuch, Standard, Leitlinie) getestet, nicht an einer. Die Lücken liegen in den Beziehungen, nicht in den Typen.

## [27.12.2026] Massenlauf Risikomanagement, Ontologie 0.5 und 0.6 (Schritt 1.10)

- Was getan: Massenlauf Risikomanagement in zwei Stufen (Budget 100 und 70 USD), alle 14.887 `ja`-Chunks: 13.317 `done`, 330 `needs_human`, 1.240 Dubletten (Text gleich, nur einmal extrahiert). Kosten rund 160 USD (0,012 USD je Chunk), 87 % der geprüften Aussagen in Ordnung. Aus den 1.948 Ontologie-Vorschlägen der Stufe 1 entstand Ontologie 0.5 (Kern, Sicherheit, Risiko: `Vulnerability`, `ThreatActor`, `LEADS_TO`, Gesetze als `Standard`, `Control.function`); Stufe 2 lief damit. Danach 0.6 (Wertelisten an Eigenschaften, `PART_OF` zwischen Klauseln).
- Was funktioniert hat: Vorschläge sammeln und gruppieren ist ein guter Weg zur Ontologie (Hauptgruppen: Schwachstellen, Gesetze, Ursache-Folge, Gliederung). Die neuen Elemente werden genutzt (892 `Vulnerability`, 110 `ThreatActor`, 442 `LEADS_TO`). Zwei Proben (erst an den alten, dann an passenden Kapiteln) trennten Rauschen von Wirkung.
- Probleme und Lösung: (1) Die erste Probe nach 0.5 zeigte mehr `needs_human` (12,4 % gegen 7,7 %), aber der Lauf-zu-Lauf-Unterschied ist bei 180 Chunks so groß, dass das nichts belegt; erst die zweite Probe an Kapiteln mit den neuen Mustern erreichte die Ziele (6,4 %, 90,8 %). Lehre: Proben an Quellen wählen, auf die die Änderung zielt, und Läufe nicht über wenige Prozentpunkte vergleichen. (2) `Standard.kind` hatte ihre Werteliste nur als YAML-Kommentar; der Extraktor schrieb rund 60 Freitextwerte. Werte, die im Prompt stehen, werden eingehalten (z. B. `direction`). Seit 0.6 stehen Wertelisten für Knoteneigenschaften im Prompt und werden beim Schreiben geprüft. (3) Der Hinweis „Quelle steht im Titel“ greift nicht immer (BAIT/MaRisk).
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: die Ontologie nach den Vorschlägen (Typen und Wertelisten), wie mit uneinheitlichen Quellen umgegangen wird (Grundschutz-Gefährdungen mischen Bedrohung, Mangel und Risiko, Mirko: drin lassen), und das Budget je Stufe.
- Was automatisch laufen kann: Gruppierung der Vorschläge, Wertelisten prüfen, Nachpflege vorhandener Werte (`scripts/normalize_values.py`, idempotent mit Bericht), Probeläufe, Stufen mit Budgetgrenze.
- Lehre: Jede Eigenschaft mit festen Werten braucht die Werteliste im Prompt und eine Prüfung beim Schreiben. Wer Werte nur im Kommentar nennt, bekommt Freitext.

## [27.12.2026] Probe Ontologie 0.6, Sichtung der neuen Elemente, Sicherheitsmodul 0.6 (Schritt 1.10)

- Was getan: Probe 0.6 an 145 `grenz`-Chunks (SP 800-53, COBIT Controls and Assurance, BAIT, Delegierte Verordnung zu DORA, 12,27 USD): `needs_human` 16 (11,0 %), 88,1 % der Aussagen in Ordnung, alle 18 neuen `Standard`-Knoten mit `kind` aus der Liste, 0 Werte verworfen. `PART_OF` zwischen Klauseln wurde nur 6-mal angelegt (Hinweis in der Definition reicht nicht). Sichtung durch Mirko (je 20 Einträge): `LEADS_TO` 16 ja, 3 teilweise, 0 falsch (1 ohne Urteil); `Vulnerability` 14 ja, 4 teilweise, 2 falsch. Danach Sicherheitsmodul 0.6 (Definition und Hinweis zu „Lack of …“), ohne Probe.
- Was funktioniert hat: Wertelisten im Prompt wirken sofort. Die Sichtung kleiner Stichproben (20 je Typ) reicht, um die Schwäche eines neuen Typs zu finden: falsche Einträge sind Ausfälle und fehlende Prüfschritte, keine Schwachstellen.
- Probleme und Lösung: Es gab keine offenen Chunks mehr für eine saubere Probe. Lösung: `grenz`-Chunks mit `--promote-borderline` vormerken, nur einzelne Dokumente laufen lassen, den Rest danach zurücksetzen (Markierung `origin = grenz`). Ohne das Zurücksetzen würde ein späteres `kg extract` alle 14.000 `grenz`-Chunks für rund 190 USD abarbeiten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: Welche neuen Typen nach der ersten Massenstufe nachgezogen werden, und ob Altdaten nach einer Schärfung neu extrahiert werden (hier nicht: bei rund 10 % falsch und 20 % teilweise trägt der Aufwand den Gewinn nicht).
- Was automatisch laufen kann: Stichprobenliste für die Sichtung (`LEADS_TO` und `Vulnerability`, Zufall mit festem Startwert, höchstens zwei je Dokument), Proben, Nachpflege von Werten.
- Lehre: `grenz`-Chunks sind schwächer als `ja`-Chunks (11 % statt 2,4 % `needs_human`), Proben an ihnen sind mit früheren Proben nicht vergleichbar. Hinweise in Definitionen steuern den Extraktor nur begrenzt (`PART_OF` zwischen Klauseln); Werte mit Liste im Prompt dagegen zuverlässig.

## [27.12.2026] Nachlauf `needs_human` Risikomanagement (Schritt 1.10)

- Was getan: `kg extract --topic risk --retry-human --batch` über 341 Chunks (5 Dubletten übersprungen): 241 jetzt `done`, 100 weiter `needs_human` (29 %), 76 % der geprüften Aussagen in Ordnung, 13,56 USD. Stand Risikomanagement danach: 13.687 `done`, 1.245 Dubletten, 100 `needs_human`. Die 100 bleiben offen (Entscheidung Mirko), sie sind 0,7 % der Chunks.
- Probleme und Lösung: Die Kostenvorschau schätzte 5,4 USD, tatsächlich 13,56 USD. Ursache: `--retry-human` lässt alle Chunks voll prüfen und extrahiert einen Teil beim zweiten Versuch erneut; beides kennt die Schätzung nicht. Schätzung für `--retry-human` künftig mit dem Faktor 2,5 lesen oder die Schätzung anpassen (offen).
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: ob `needs_human`-Chunks nachgezogen werden (hier rund 70 % Erfolg bei rund 0,04 USD je Chunk) und wo man die Reste lässt.
- Was automatisch laufen kann: der Nachlauf mit Batch, solange die Obergrenze je Lauf gesetzt ist.
- Lehre: Chunks, die einmal durchgefallen sind, brauchen etwa das Dreifache der Kosten eines normalen Chunks (0,04 gegen 0,012 USD) und ergeben seltener saubere Aussagen. Einmal nachlaufen genügt.

## [27.12.2026] `grenz` Stufe A und Scout-Prompt-Test Risikomanagement (Schritt 1.10)

- Was getan: `grenz`-Chunks mit Score ab 0,62 extrahiert (`--promote-borderline --min-score 0.62`, Batch, Budget 35 USD): 1.599 Chunks, 85 Dubletten übersprungen, 1.571 `done`, 28 `needs_human` (1,8 %), 5.660 Entitäten und 2.331 Beziehungen, 89 % der Aussagen in Ordnung, 19,40 USD (Schätzung 25). 62 % der Entitäten waren neu im Graphen. Sichtung durch Mirko an 20 Chunks: 15 ja, 1 teilweise, 4 nein. Danach Scout-Prompt v0.5 (themenneutral, Verweislisten und Zuordnungstabellen als `nein`) gegen v0.4 an Mirkos 30 Urteilen, den 20 Sichtungs-Chunks und der Kalibrierung (477) getestet, 0,35 USD.
- Was funktioniert hat: Der Score ist ein besserer Maßstab für `grenz` als das Urteil des Scouts: ab 0,62 waren 75 % der `grenz`-Chunks nützlich, so viele wie bei den `ja`-Chunks der ersten Stichprobe. Die Sichtungsliste mit Entitäten je Chunk zeigt schnell, was ein Chunk dem Graphen bringt.
- Probleme und Lösung: Die Scout-Begründungen zu Risikomanagement erwähnten oft Identitäten und Berechtigungen, weil `prompts/scout.md` v0.4 IAM-Formulierungen enthält. Der Test zeigte aber keine Verbesserung durch v0.5 (17 von 30 gleich wie Mirko, beide Fassungen); derselbe Prompt schwankt zwischen zwei Läufen um bis zu 4 von 30. Die Ursache der zu strengen Urteile ist die Vorsicht des Modells bei `grenz`, nicht der Prompttext. v0.5 wurde verworfen (Datei zurückgesetzt), ein neuer Scout-Lauf (rund 26 USD) lohnt sich nicht. Ein `ja` der Sichtung heißt nicht, dass der Chunk viel liefert: gut die Hälfte ergab nur 1 bis 3 Entitäten, Verweislisten und Zuordnungstabellen ergeben viele leere `StandardClause`-Knoten.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: bis zu welchem Score `grenz` mitläuft (hier ab 0,62, Mirko: weitere Stufen lohnen sich nicht), und ob Verweislisten und Zuordnungstabellen ins Thema gehören.
- Was automatisch laufen kann: `--min-score`/`--max-score` zum Vormerken und für die Kostenvorschau, Stichprobenliste, Prompt-Vergleich gegen die Urteile der Fachperson.
- Lehre: Bei `grenz` nach Score in Stufen vorgehen und nach der ersten Stufe stoppen, sobald die Fachperson den Nutzen nicht mehr sieht. Prompt-Änderungen am Scout nur mit mindestens zwei Läufen derselben Fassung als Vergleich bewerten, sonst ist die Schwankung größer als der Effekt.

## [27.12.2026] Nachnutzbarkeit für Folgeprojekte (Schritt 1.11)

- Was getan: Zehn benannte Abfragen `queries/*.cypher` (Begriff nachschlagen, Entitäten suchen, Belege, Kontrollen zu Risiko und Anforderung, Anforderungen und Zuordnungen von Standards, Ablaufschritte, Risikoursachen, Themenüberblick), Lader `src/kg/queries.py`, Befehl `kg query`, MCP-Werkzeuge `list_named_queries` und `named_query`, Test `tests/test_queries.py` (jede Abfrage läuft mit ihrem Beispiel gegen den Graphen), Anleitung und Vorlagen `docs/folgeprojekt.md`. Abnahmetest aus einem leeren Ordner (nur `.mcp.json` und der `CLAUDE.md`-Abschnitt): die IAM-Frage zur Rezertifizierung und die FAIR-Frage zur Verlustereignishäufigkeit wurden mit Titel und gedruckter Seite beantwortet.
- Was funktioniert hat: Eine Abfrage je Frageform mit Kopfzeilen (Zweck, Parameter, Spalten, Beispiel) lässt sich vollständig automatisch prüfen; der Test fängt Spaltenänderungen im Datenmodell. Die Belege (Titel, Seite, Zitat) sind in jeder Zeile, weil die Provenance an den Beziehungen steht.
- Probleme und Lösung: `entity_id` gab es schon (Typ und normalisierter Name), `MERGED_INTO` aus Ergänzung 01 wird durch `SAME_AS` ersetzt. Dieselbe Sache steht oft unter mehreren Entitäten (Typ verschieden, `define_term` für „SoD“ liefert sechs), `SAME_AS` verbindet bisher nur wenige Paare. Das bleibt offen (Lesen über `SAME_AS`). Spaltennamen wie `from`, `to`, `order` sind in Cypher Schlüsselwörter und mussten umbenannt werden.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: ob Folgeprojekte immer mit dem Graphen laufen (hier ja, deshalb kein Export), welche Fragen als benannte Abfragen stabil sein sollen.
- Was automatisch laufen kann: alle Abfragen, ihr Test und das Verzeichnis (`kg query`), Neue Themen brauchen keine eigenen Abfragen, sie nutzen den Parameter `topic`.
- Lehre: Eine kleine lesende Schnittstelle mit festen Namen und Belegfeldern ist für Folgeprojekte wichtiger als ein Export; der Server und die `CLAUDE.md`-Vorlage reichen, damit ein leeres Projekt belegte Antworten bekommt.

## [28.12.2026] Lesen über `SAME_AS` (Nachtrag zu Schritt 1.9 und 1.11)

- Was getan: Alle benannten Abfragen folgen `SAME_AS` bis drei Schritte, seit 29.12.2026 fünf (Parameter `follow_same_as`, Vorgabe `true`): Die gefundene Entität wird um ihre verknüpften Entitäten erweitert, bevor Beziehungen und Belege gelesen werden. `define_term` liefert `group_id` (kleinste `entity_id` der Gruppe), `sources_of_entity` zeigt zusätzlich, zu welcher Entität ein Beleg gehört. Test mit einem echten Paar aus dem Graphen. Die Suche `search_chunks` arbeitet auf Chunks und braucht `SAME_AS` nicht.
- Was funktioniert hat: Die Erweiterung steht immer vor dem Lesen der Beziehungen; so bleiben alle Abfragen zeilenweise unverändert und liefern Quelle und Seite je Beziehung.
- Probleme und Lösung: Die Wirkung ist klein, weil `SAME_AS` nur 9 Paare enthält (alle IAM, gleicher Typ, Schritt 1.9 am Pilotumfang). Die Kandidatensuche `kg resolve` vergleicht alle Entitäten paarweise in Python und ist für 16.000 bis 23.000 Entitäten je Thema zu langsam (der Trockenlauf brach nach über fünf Minuten ab, die Ähnlichkeitsmatrix würde rund 2 GB belegen). Derselbe Begriff steht zudem oft mit verschiedenen Typen (Principle, Concept, Control) und in beiden Themen; die Zusammenführung innerhalb eines Typs deckt das nicht ab.
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: ob verschiedene Typen mit gleichem Namen dieselbe Sache sind (nein, wenn es sich um Kontrolle und Risiko handelt) und ob Themen untereinander zusammengeführt werden.
- Was automatisch laufen kann: Kandidaten über gleichen Namen oder Alias (exakter Schlüssel, ohne Paarvergleich) und das Modellurteil; die Rücknahme mit `--undo` bleibt.
- Lehre: Zusammenführung im großen Maßstab braucht eine Kandidatensuche über Schlüssel (normalisierter Name oder Alias) statt des Paarvergleichs aller Entitäten.

## [29.12.2026] Zusammenführung im großen Maßstab (Nachtrag zu Schritt 1.9)

- Was getan: Kandidatensuche über Schlüssel (gleicher Typ, gemeinsamer normalisierter Name oder Alias, `--method key`, auch `--topic all`): 8.017 Paare statt eines Paarvergleichs über alle Entitäten. Probe mit 150 Paaren (0,45 USD), Sichtung durch Mirko an 19 Paaren, dann Massenlauf (Sonnet 5.5, Prompt `resolve.md` 0.1, Budget 25 USD): 3.361 `SAME_AS`, 1.310 unsichere Paare im Bericht, 5.648 von 38.248 Entitäten verknüpft, größte Gruppe 16, Kosten rund 23 USD (0,003 USD je Paar).
- Was funktioniert hat: Die Sichtung blind (Modellurteil nicht sichtbar) zeigte, dass das Modell vorsichtig ist: von 9 „gleich“ waren 7 bei Mirko „ja“, 2 „unsicher“, keines „verschieden“; dafür erkannte es nur 7 von 12 „ja“. Fehlende Verknüpfungen schaden weniger als falsche, deshalb blieb der Prompt unverändert. Die Zahlenregel (verschiedene Zahlen im Namen = verschieden) und der Union-Find (schon verbundene Paare überspringen) sparen Aufrufe.
- Probleme und Lösung: Der erste Massenlauf brach bei Paar 1.704 ab, weil das Modell einmal eine Antwort ohne Feld `verdict` lieferte. Jetzt einmal wiederholen, dann „unsicher“. Der Fortsetzungslauf beurteilte die „verschiedenen“ und „unsicheren“ Paare des Abbruchs erneut (rund 3 USD Mehrkosten), weil Urteile ohne `SAME_AS` nicht gespeichert werden; Verbesserung offen: auch „verschieden“ als Urteil ablegen. Der alte Embedding-Weg lief über fünf Minuten (O(n²)).
- Was ein Nutzer bei einem neuen Thema selbst entscheiden muss: ob Entitäten verschiedenen Typs mit gleichem Namen verknüpft werden (hier nein, Kontrolle und Risiko sind nicht dasselbe), das Budget, und ob die unsicheren Paare (hier 1.310) entschieden oder nur stichprobenhaft gesichtet werden.
- Was automatisch laufen kann: Kandidatensuche, Modellurteil, Schreiben von `SAME_AS`, Rücknahme je `run_id`.
- Lehre: Bei Zusammenführung lieber zu vorsichtig als zu großzügig; vor dem Massenlauf eine blinde Sichtung von rund 20 Paaren. Der Massenlauf braucht eine Abfangstelle für Formatfehler des Modells, sonst gehen nach Stunden Läufe verloren.
