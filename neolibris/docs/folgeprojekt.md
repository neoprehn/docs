# Neolibris in einem Folgeprojekt nutzen

**Stand:** 27.12.2026 (Schritt 1.11)
**Bezug:** [Ergänzung 01](ergaenzung-01-nachnutzung-themen-ui.md) (Rollenverteilung), [Runbook](runbook-weiterer-rechner-und-thema.md)

Ein Folgeprojekt (zum Beispiel eine IAM-Lösung) liest die Literatur im Graphen **nur lesend** über den MCP-Server von Neolibris. Der Graph läuft dabei immer (Neo4j und Ollama aus dem Neolibris-Repo); einen Export gibt es nicht. Projektentscheidungen stehen im Folgeprojekt, nicht im Graphen.

## 1. Einrichten (zwei Dateien im Folgeprojekt)

1. **`.mcp.json`** im Wurzelordner des Folgeprojekts: Inhalt von [mcp-vorlage.json](mcp-vorlage.json) (Pfad zum Python im venv von Neolibris anpassen, falls Neolibris woanders liegt). Der Server liest die Zugangsdaten selbst aus der `.env` von Neolibris, im Folgeprojekt liegen keine Schlüssel.
2. **Abschnitt in der `CLAUDE.md`** des Folgeprojekts: der Text unten.
3. Beim ersten Start in Claude Code die `.mcp.json` freigeben („Server neolibris“ erlauben).

Voraussetzung: Neo4j (Port 17687) und Ollama laufen (`docker compose up -d` im Neolibris-Ordner, Ollama gestartet).

## 2. Vorlage für die CLAUDE.md des Folgeprojekts

```markdown
## Fachliteratur (Neolibris, nur lesen)
Fachwissen (Definitionen, Kontrollen, Anforderungen, Standards, Abläufe) kommt aus dem Literaturgraphen über den
MCP-Server `neolibris`. Er ist rein lesend; nichts in den Graphen schreiben.
- Zuerst `list_named_queries` und dann `named_query` (zum Beispiel `define_term`, `controls_for_risk`,
  `requirements_of_standard`, `process_steps`); sie liefern strukturierte Antworten mit Beleg. Für Freitextfragen
  `search_chunks`: deutsche Fragen in 2 bis 4 englische Formulierungen übersetzen (`queries`) und feste Fachbegriffe,
  Abkürzungen und Phrasen als `keywords` mitgeben.
- Belege immer mit Titel und gedruckter Seite angeben (Felder `title`, `page`), dazu das Zitat, wenn es die Aussage stützt.
- Aussagen mit `confidence` unter 0,6 nur als unsicher kennzeichnen. Gleiche Begriffe können unter mehreren Entitäten
  stehen (Typ und Thema verschieden); bei Widersprüchen beide nennen.
- Entscheidungen und Anforderungen an dieses Projekt gehören hierher in das Projekt, nicht in den Graphen.
```

## 3. Benannte Abfragen (stabile Schnittstelle)

Die Abfragen liegen unter `queries/*.cypher` im Neolibris-Repo, sind themenneutral (Parameter `topic`: `iam`, `risk` oder leer für alle) und liefern immer Titel, gedruckte Seite und Zitat. Ändert sich das Datenmodell, werden nur diese Dateien angepasst; Folgeprojekte nutzen die Namen.

| Abfrage | Frage |
|---|---|
| `define_term` | Was bedeutet der Begriff? Typ, Definition, Belege, Aliase |
| `search_entities` | Welche Entitäten enthalten diesen Namensteil? |
| `sources_of_entity` | Alle Belege einer Entität (Provenance) |
| `controls_for_risk` | Welche Kontrollen mindern dieses Risiko oder diese Schwachstelle? |
| `controls_for_requirement` | Welche Kontrollen oder Abläufe erfüllen diese Anforderung? |
| `requirements_of_standard` | Welche Anforderungen stehen in diesem Standard? |
| `standard_mappings` | Wie hängen Standards und Klauseln zusammen (Zuordnung, Verweis)? |
| `process_steps` | Welche Schritte hat dieser Ablauf, wer ist beteiligt? |
| `risk_chain` | Welche Ursachen führen zu diesem Risiko? |
| `topic_overview` | Was enthält das Thema (Entitäten je Typ)? |

Aufruf von Hand: `.venv\Scripts\python.exe -m kg.cli query define_term -p term="segregation of duties"`; ohne Namen zeigt `kg query` das Verzeichnis. Standardmäßig zählen nur Belege mit `confidence` ab 0,6 (`min_confidence`).

## 4. Stabile IDs und Grenzen

- Jede Entität hat eine dauerhafte `entity_id` (aus Typ und normalisiertem Namen); Folgeprojekte verweisen auf sie, nicht auf den Namen. Bei Zusammenführungen steht `SAME_AS` (nichts wird gelöscht), die Abfrage `define_term` nennt verknüpfte IDs in `same_as`.
- Dieselbe Sache kann unter mehreren Entitäten stehen (zum Beispiel „Segregation of Duties“ als Principle, Concept und Control). Alle benannten Abfragen folgen `SAME_AS` (Parameter `follow_same_as`, Vorgabe `true`, bis zu drei Schritte): Wer nach einer Entität fragt, bekommt auch die Belege und Beziehungen der verknüpften Entitäten; `define_term` nennt die Gruppe in `group_id`. `SAME_AS` verbindet bisher nur 9 Paare (IAM, gleicher Typ), die Mehrfachtreffer bleiben also zahlreich; bei Abfragen mehrere Treffer erwarten.
- `needs_human`-Chunks und `grenz`-Chunks sind nicht im Graphen oder nur teilweise (siehe CLAUDE.md, Stand). Fehlende Antworten heißen nicht, dass die Literatur nichts dazu sagt.
