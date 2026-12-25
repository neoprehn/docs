# Mehrfache Verkehrsnachweise zu Schwachstellen

:::{note}
**Übersetzung.** Diese Seite ist eine deutsche Übersetzung von `docs/finding-traffic-evidence-en.md` (Commit-Stand `5d6232b4e99d7083b82fd9d5c300bb9dd0f43819`, 2026-10-07) aus dem Repository neo-artex, einem Fork von [jiwoochris/artex-global](https://github.com/jiwoochris/artex-global). Maßgeblich ist das englische Original. Befehle, Code, Dateinamen, API-Pfade und Bezeichner sind im Original belassen.
:::

> Dieses Dokument ist eine englische Übersetzung des ursprünglichen (vorgelagerten) ARTEX-Designdokuments. Es hält für Mitwirkende und Maintainer den Entwurf der Funktion fest, die Schwachstellen mit Verkehrsnachweisen verknüpft. Das (chinesische) Original ist erhalten in
> [`finding-traffic-evidence-zh.md`](https://github.com/jiwoochris/artex-global/blob/main/docs/finding-traffic-evidence-zh.md).
>
> Koreanische Fassung: **[취약점 다중 트래픽 증거 (finding-traffic-evidence-ko.md)](https://github.com/jiwoochris/artex-global/blob/main/docs/finding-traffic-evidence-ko.md)**.

Das Panel **Verknüpfter Verkehr** in der Detailansicht einer Schwachstelle unterstützt die Mehrfachauswahl über Seiten hinweg, die Eingabe einer Rolle und einer Beschreibung, das Ordnen und das Aufheben der Verknüpfung. Auch auf der Verkehrsseite lassen sich mehrere Datensätze gleichzeitig auswählen und mit einer einzelnen vorhandenen Schwachstelle verknüpfen. Schwachstellennachweise, die eine Aufgabe erbt, sind schreibgeschützt; um sie zu ändern, müssen Sie in die Quellaufgabe wechseln.

Das **automatische Verknüpfen von Verkehr durch den Agenten** in den Systemeinstellungen ist standardmäßig aus; seine Lese-/Schreibschnittstelle ist `agent_traffic_binding` unter `/api/settings`. Das Einschalten erhöht den Token-Verbrauch, der aus der Prüfung von Anfragen/Antworten, aus Werkzeugaufrufen und aus dem Prompt entsteht, und die neue Einstellung gilt ab dem Agenten der nächsten Runde. Solange sie aus ist, sind die Parameter der automatischen Verknüpfung und das ergänzende Verknüpfungswerkzeug verborgen, die Hinweise zur automatischen Verknüpfung werden nicht eingespeist, und automatische Verknüpfungen, die eine bereits laufende Sitzung neu einreicht, werden abgelehnt. Manuelles Verknüpfen, Verkehrserfassung sowie das Lesen oder Exportieren gespeicherter Nachweise bleiben unberührt.

Ist die Funktion eingeschaltet, ist der Standardablauf: den Befund speichern → den Report-Agenten automatisch auslösen → Verkehr gegenprüfen und verknüpfen → den Bericht gegen die neueste Nachweisversion schreiben. In `evidence` hinterlegt der Reporter die Verifizierungsbefehle, die wichtigste Ausgabe sowie die echten Verkehrs-IDs und deren Rollen, die bereits vorliegen. Der Report-Agent kombiniert die Schwachstellendetails mit dem Ausführungsprotokoll, bestätigt mit `traffic_search` / `traffic_get`, ruft dann `bind_finding_traffic` auf, liest die neueste `version` und speichert den Bericht. Ist der Schalter aus, erhält der Report-Agent die rohen Werkzeuge zum Suchen/Lesen von Verkehr nicht zusätzlich und verknüpft nicht automatisch; er kann weiterhin manuell verknüpfte Snapshots lesen und einen Bericht erzeugen.

Es bleibt mit bestehenden Aufrufern kompatibel. Sie können weiterhin ausdrücklich und sofort über `traffic_refs` / `evidence_hint_id` von `report_finding` verknüpfen. Das Verknüpfen ist optional. Bei einer Nicht-HTTP-Schwachstelle wie TCP, wenn noch nichts erfasst wurde oder wenn Sie den genauen Datensatz nicht finden, dürfen Sie die Verweise weglassen und trotzdem normal berichten und den Bericht schreiben. Wir empfehlen, andere überprüfbare Nachweise – Befehlsausgaben, Logs und so weiter – zu hinterlassen und zu erklären, warum Sie nicht verknüpft haben; es wird kein neues Pflichteingabefeld hinzugefügt. Jede eingereichte ID muss gültig und ihr Body intakt sein. Schlägt auch nur eine fehl, wird der gesamte Verknüpfungsvorgang dieses Aufrufs zurückgerollt. Schlägt ein ausdrückliches Verknüpfen beim Berichten fehl, wird der gesamte Bericht zurückgerollt. Das erneute Anhängen desselben Snapshots fügt keine Verknüpfung hinzu und überschreibt die Beschreibung nicht.

## Agenten-ID-Schema und Berichtsversion

Zu `report_finding` wurden neue optionale Parameter hinzugefügt; die Reihenfolge des Arrays ist die anfängliche Nachweisreihenfolge:

```json
{
  "traffic_refs": [
    {"traffic_id": "real traffic ID", "role": "baseline", "note": "normal account request"},
    {"traffic_id": "another real traffic ID", "role": "proof", "note": "reproduction request"}
  ]
}
```

Die Rollen sind `baseline` (normale Kontrolle), `proof` (Schwachstellennachweis), `verification` (ergänzende Verifizierung) und `supporting` (stützender Nachweis, der Standard). Gleichen Sie zuerst mit `traffic_search` / `traffic_get` gegen echte Datensätze ab. Nutzen Sie die Domain und den Zeitstempel nur, um Kandidaten einzugrenzen, und nehmen Sie keine Aufgabenzuordnung an.

Der Prompt stützt sich auf die [Hinweise zum Schwachstellenmeldewerkzeug von CyberStrikeAI](https://github.com/RuoJi6/CyberStrikeAI/blob/54d56774b8bd285817d16d48b70a4a5e6e0963f7/internal/app/vulnerability_tools.go), kombiniert mit der Konvention dieses Projekts zum optionalen Verknüpfen, fügt aber keine Regel hinzu, die eine Begründung für das Nichtverknüpfen verpflichtend macht. IDs dürfen nicht geraten werden, und Sie sollten nicht wiederholt sondieren, nur um Nachweise aufzufüllen.

Die erste Zeile des Rückgabewerts bleibt `finding recorded: <exploration node ID>`. Das darauf folgende JSON liefert die `finding_id` des eigenständigen Schwachstellendatensatzes, die `finding_node_id` des Explorationsknotens und eine Zusammenfassung der Verknüpfung.

- `get_finding_traffic(finding_id)` verwendet die **ID des eigenständigen Schwachstellendatensatzes** und gibt eine geordnete Liste zusammen mit `version` zurück. Mit `binding_id`, `side=request|response`, `offset` und `length` lässt sich in Segmenten lesen, wobei jedes Segment auf 8192 Bytes begrenzt ist.
- Die `finding_id` von `update_finding_report` **verwendet weiterhin die ID des Explorationsknotens.** Tragen Sie in das neu hinzugefügte `evidence_version` die Version ein, die Sie tatsächlich gelesen haben. Ändern sich die Nachweise, während der Bericht erzeugt wird, wird ein Schreibvorgang mit der alten Version abgelehnt, sodass Sie erneut lesen und neu erzeugen müssen.
- Wird bei einem alten Berichtsaufruf keine Version übergeben, gilt das nicht als Überschreiben vorhandener Verkehrsnachweise. Ändern sich eine Verknüpfung, eine Beschreibung, eine Rolle oder die Reihenfolge, wird der vorhandene Bericht als aktualisierungsbedürftig markiert.

Bei eingeschalteter automatischer Verknüpfung können `add_hint` / `add_task_hint` `traffic_refs` an einem einzelnen Hinweis oder an jedem Element eines Batches `hints` speichern. Wenn der Planner stellvertretend berichtet, kann er `evidence_hint_id` übergeben, um die Verweise innerhalb des Hinweises für diese Aufgabe eindeutig auszuwählen; vererbte Hinweise kann er nicht referenzieren. Das System rät keine Verknüpfung aus der Domain, dem Zeitstempel oder dem Browserverlauf. Eine fehlgeschlagene Einreichung erzeugt keine teilweise gebildete Schwachstelle und löst den Bericht nicht vorzeitig aus.

Fehlt einer vorhandenen Schwachstelle eine Verknüpfung, können Sie sie mit `bind_finding_traffic(finding_id, traffic_refs)` ergänzen, ohne sie erneut zu registrieren. `list_findings` / `list_task_findings` / `node_detail` / `get_task_node_detail` geben ausdrückliche `finding_id` und `finding_node_id` zurück, und das alte `id` behält seine Bedeutung als Explorationsknoten.

Beim Start werden dem alten Werkzeugschema nur optionale Eigenschaften hinzugefügt; die ursprüngliche Standardverknüpfung des Verkehrswerkzeugs wird auch auf den Report-Agenten ausgedehnt, und das ergänzende Verknüpfungswerkzeug bleibt standardmäßig dem Report-Agenten überlassen. Benutzerdefinierte Verknüpfungslisten, Prompts, Beschreibungen und der Aktivierungszustand bleiben unverändert erhalten. Hinweise werden erst nach dem Abschluss der endgültigen Werkzeugzusammenstellung auf einmal ergänzt. Die Berichtsrolle ist dafür verantwortlich, bereits vorliegende Nachweise zu übergeben, und der Report-Agent dafür, gegenzuprüfen, zu verknüpfen und den Bericht zu schreiben. Hat eine Plattformkonversation keinen Aufgabenkontext, muss sie als strukturierten Hinweis an den Aufgaben-Agenten übergeben und darf nicht direkt berichten. Bevor eine Aufgabe als abgeschlossen beurteilt wird, müssen zuerst die bereits vorliegenden Nachweise übergeben werden; gibt es keinen Verkehr zum Verknüpfen, wird nicht zwangsweise gewartet. Ein fehlgeschlagenes `report_finding` löst den Report-Agenten nicht aus.

## API

Der Basispfad ist `/api/exploration/findings/{finding_id}/traffic` und verwendet die ID der eigenständigen Schwachstelle. Die Authentifizierung folgt dem bestehenden Schema, und `context_task` prüft die Sichtbarkeit der Aufgabe und ob vererbte Lesezugriffe schreibgeschützt sind.

Anfrage und Rückgabe je Methode und relativem Pfad lauten wie folgt:

- `GET`: gibt die geordnete Zusammenfassung, die Nachweisversion und die vom Bericht übernommene Version zurück.
- `POST`: fügt `{"traffic_refs":[...]}` in einem einzelnen Batch hinzu.
- `PATCH /{binding_id}`: bearbeitet mit `{"version":1,"role":"proof","note":"description"}`.
- `DELETE /{binding_id}`: löscht mit `{"version":1}`.
- `PUT /order`: ordnet neu mit `{"version":1,"binding_ids":["2","1"]}`; die Liste muss vollständig sein.
- `GET /{binding_id}`: gibt die Snapshot-Metadaten und eine längenbegrenzte Body-Vorschau zurück.
- `GET /{binding_id}/body`: nimmt `side`, `offset` und `length` entgegen und lädt mit `download=1` die vollständigen rohen Bytes herunter.

Ein Konflikt bei Version bzw. Reihenfolge oder ein Schreibvorgang während einer laufenden Archivierung gibt `409` zurück, ein Schreibvorgang gegen ein vererbtes Element gibt `403` zurück, und eine Verknüpfung, die nicht existiert oder nicht zur Schwachstelle gehört, gibt `404` zurück. Schlägt das Lesen und Verifizieren von Verkehr oder Anhängen fehl, wird ein eindeutiger Fehler zurückgegeben.

## Speicherung und Migration

Beim Start wird gegen PostgreSQL eine idempotente Migration ausgeführt. Sie fügt die Tabellen `traffic_evidence_snapshots` und `finding_traffic_bindings` sowie die Spalten `findings.evidence_version` / `report_evidence_version` (Standardwert `0`) neu hinzu. Ergänzende Verknüpfungen werden nicht aus früherem Text erraten.

Ein Snapshot speichert die ursprüngliche Verkehrs-ID, den Erfassungszeitpunkt, die URL, die Methode, den Status, die Request-/Response-Header, die Body-Länge und den SHA-256. Der Body wird nach Hash unter `<data>/evidence/blobs/<first two characters>/<hash>.bin` gespeichert, getrennt von dem der Bereinigung unterliegenden `data/traffic`, damit mehrere Schwachstellen einen Snapshot bzw. Body teilen können. Ein Snapshot bietet keine Schnittstelle zum Aktualisieren seines Inhalts, und wenn die Verifizierung nicht übereinstimmt, schlagen Lesen und Export fehl.

Unter der ursprünglichen Schreibsperre des Verkehrs wird der vollständige Body gelesen, einschließlich großer Body-Blobs und alter Verzeichnisdatensätze. Die Datei wird zuerst persistiert und verifiziert; dann erfasst eine einzige PostgreSQL-Transaktion den Explorationsknoten, die Intent-Beziehung, die Schwachstelle, den Snapshot und die Verknüpfung, und erst nach dem Commit wird der Planner benachrichtigt. Bei einem Fehler können nicht referenzierte Dateien zurückbleiben, aber es entsteht kein teilweise erfasster Geschäftsdatensatz.

Die PostgreSQL-Advisory-Lock `7337741004` koordiniert Nachweisdateien und SQL-Verweise. Eine Zeilensperre auf der Aufgabe verbietet Nachweisänderungen, nachdem sie zur Archivierung eingereiht wurde. Restore hält die Nachweissperre über den gesamten Vorgang, von der Installation des Bodys bis zum Commit der Metadaten. Das Löschen einer Schwachstelle löscht kaskadierend auch ihre Verknüpfungen.

Der Cleaner läuft stündlich und gewinnt nur den Inhalt von Aufgaben zurück, die nicht referenziert und nicht in Bearbeitung sind, mit einer Mindestverzögerung von 24 Stunden. Die gewöhnliche Verkehrsbereinigung berührt das Nachweisverzeichnis nicht. Beim Sichern heißer Daten sichern Sie PostgreSQL und `data/evidence` gemeinsam.

## Export und Archivierung

Markdown enthält die geordnete Nachweisliste und die Version, JSON ergänzt die Metadaten, und CSV ergänzt die Anzahl und die Verknüpfungs-IDs. `md-zip` behält das Schwachstellen-Markdown bei und liefert zugleich die folgende Struktur:

```text
evidence/<finding_id>/<binding_id>/
  manifest.json
  request.http
  response.http
  request.bin
  response.bin
```

Markdown verweist mit relativen Links auf die Pakete. Bevor der Download gesendet wird, schließt es das Kopieren der Anhänge, die Hash-Prüfung, die Komprimierung, die Synchronisierung auf den Datenträger und die CRC-Leseprüfung jedes ZIP-Eintrags ab. Fehlt ein Eintrag oder ist er beschädigt, schlägt der gesamte Download fehl. Ein vollständiger Anhang bewahrt die rohen Binärbytes exakt.

Archiv v3 sammelt Snapshots und Bodies anhand der Beziehungen zwischen Schwachstellen und Verknüpfungen, ohne vom ursprünglichen Verkehr oder der Domain abzuhängen. Es bereinigt heiße Daten erst, nachdem die Paketverifizierung abgeschlossen ist, und behält gemeinsam genutzte Nachweise. Restore verifiziert zuerst den installierten Body, stellt dann die Metadaten und Verknüpfungen in einer Transaktion wieder her und unterstützt Wiederholungen bei Fehlern. v1/v2 lassen sich weiterhin wiederherstellen, und fehlende neue Felder werden ausdrücklich mit `0` gefüllt.

## Verifizierung und Grenzen

Jedes Testpaket hat seine eigene frisch angelegte PostgreSQL-Testdatenbank, angegeben über `ARTEX_PG_DSN`, damit zurückgebliebene Aufgaben-/Modell-Fixtures keine Hintergrundausführung auslösen. Führen Sie die vollständige Testsuite der betroffenen Pakete aus und vergewissern Sie sich, dass kein Test wegen fehlender Konfiguration übersprungen wurde:

```sh
# Set ARTEX_PG_DSN to the relevant isolated test database before running each package. If the explicit setting fails, it must raise an error.
go test ./<package> -count=1
go test -race -p 1 ./evidence ./db ./agent ./server -run 'TestEvidence|TestFindingTraffic|TestFindingEvidence|TestReportFindingAtomicContract|TestTaskArchive'
```

Die Frontend-Verifizierung umfasst `npx tsc --noEmit`, eine Biome-Prüfung der betroffenen Dateien, einen Webpack-Build und einen statischen Export mit `NEXT_EXPORT=1`. Verwenden Sie ein eigenes Cache-Verzeichnis, damit ein laufender Dev-Server nicht überschrieben wird.

Die lokale End-to-End-Abnahme verwendet einen eigenen Port, ein kontrolliertes HTTP-/Domain-HTTPS-Ziel und ein temporäres Datenverzeichnis und deckt die beiden Einstiegspunkte der Verknüpfung, die Auswahl über Seiten hinweg, Reihenfolge/Beschreibung, Fehlerhinweise, vererbte Schreibsperre und Download ab. Sie deckt auch den Export nach dem Löschen des ursprünglichen Verkehrs, die Archivierung, die Rückgewinnung heißer Bodies und die Wiederherstellung mit Hash-Verifizierung ab.

Die erste Version verwendet eine globale Koordinationssperre für Nachweise. Solange eine Massenverknüpfung, ein Export oder ein langsamer Anhang-Download läuft, können andere Nachweisoperationen warten. Ohne Aufzeichnung oder vollständigen Body lassen sich Nachweise nicht erfinden. Diese Funktion ändert den Erfassungsschalter nicht und behebt auch nicht das Zertifikatsproblem beim direkten Zugriff auf eine IP über HTTPS.
