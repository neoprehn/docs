# Funktionsreferenz

Was macht welcher Befehl in der Ribbon-Bar — und was bedeuten die Auswahlmöglichkeiten.

## Startseite

Einstiegspunkt vor der eigentlichen Auswertung: **eine Box je System (Firma und Mandant), sortiert nach
Mandantennummer**, darin je Dataset (Zeitscheibe) eine Karte. Als Titel der Box steht zunächst die Firma aus `T000`;
über das Stift-Symbol lässt er sich frei ändern (leer = zurück zum Standard). Der Titel bleibt auch nach einem
Neuimport erhalten. Je Dataset genau **eine** Karte mit Stichtag (bzw. Dataset-ID, wenn kein Stichtag
hinterlegt ist); das jeweils neueste Dataset je Mandant trägt die Markierung „Aktuell". Hat ein
Dataset **mehrere Läufe** (z. B. erneute Auswertung mit anderem Scope), zeigt die Karte ein
Dropdown zur Lauf-Auswahl (Standard: neuester Lauf) — Badges **Findings**/**Regeln**/optional
**Sleeping** sowie das Ruleset beziehen sich immer auf den gerade im Dropdown gewählten Lauf.
Datasets ganz ohne Lauf (frischer Import, noch nicht ausgewertet) zeigen nur einen Hinweis statt
der Badges. **Öffnen** springt direkt in die Auswertung (`analysis.html`) zum gewählten Lauf.

**Compliance.** Die aktuelle Karte trägt neben „Aktuell“ den Knopf **Compliance**; seine Farbe zeigt das Ergebnis
(grün erfüllt, gelb Empfehlung nicht erfüllt, rot Anforderung nicht erfüllt, grau nicht bewertbar). Er öffnet eine
eigene Seite mit zwei Reitern:

- **Mandanteneinstellungen:** Der Produktivmandant (`CCCATEGORY = P`) aus `T000` gegen die Punkte 2.1 und 2.2 des
  DSAG-Prüfleitfadens SAP ERP 6.0: keine Änderungen an mandantenabhängigen Objekten (`CCCORACTIV = 2`, sonst rot),
  keine Änderungen an Repository und mandantenübergreifendem Customizing (`CCNOCLIIND = 3`) und Schutz vor
  Überschreiben (`CCCOPYLOCK = X` oder `L`), beides Empfehlungen (sonst gelb). Darunter stehen alle Mandanten des
  Systems. Systemänderbarkeit (SE06), Anmeldbarkeit von `SAP*` und die Protokollierung von `T000` sind aus dem
  Extrakt nicht prüfbar.
- **Release & Komponenten:** `SAP_BASIS`- und `S4CORE`-Release, installierte Komponenten (`CVERS`) und
  Produktversionen (`PRDVERS`) als Information ohne Bewertung.

Die Seite liest die Quelldateien im Importordner des Datasets. Ein neuer Import ist nicht nötig; ohne `T000` bzw.
`CVERS` steht ein Hinweis da.

**Ribbon auf der Startseite.** Über den Reitern stehen die Funktionen in vier Gruppen: **1 · Daten** (Import, Geführter Import, Geführter Import (zeitgesteuert)),
**2 · Auswertung** (Alle gemeinsam — ab zwei Datasets; Vergleichen — sobald zwei Datasets gewählt sind; Systemübergreifend),
**3 · Sichern** (Backup / Restore) und **4 · Verwalten** (Löschen). **Backup / Restore** erstellt ein Backup des gewählten Datasets
(optional „danach leeren“) und listet vorhandene Backups mit „Wiederherstellen“ (Re-Import) und „Herunterladen“; Lauf-Backups bleiben in
der Auswertung. **Löschen** entfernt das gewählte Dataset samt Läufen und systemübergreifenden Prüfungen nach Rückfrage; im
„Gefahrenbereich“ löscht „Alle Datasets löschen…“ alles — nur nach Eingabe eines Bestätigungswortes.

**Zwei Wege für einen neuen Import:** „Import“ springt direkt zur Auswertungsseite (Import-Dialog); „✨
Geführter Import“ startet dort sofort den 7-Schritte-Assistenten bei Schritt ①
Import — der zeigt vor dem eigentlichen Hochladen eine Übersicht vorhandener Datasets, um genau
die Verwechslung aus dem Nutzer-Fund unten zu vermeiden.

**Geführter Import (zeitgesteuert).** Eigene Funktion neben dem normalen Assistenten (Ribbon „1 · Daten"): einmal
alles durchklicken, danach läuft der Rest ohne Sie. Drei Schritte: **① Daten** — ZIP hochladen (Extraktor-Paket,
SE16-`.txt` oder `.csv`; die Daten werden nur nach `data/import/<Dataset>` **abgelegt**) oder einen vorhandenen
Importordner wählen, dazu Quellformat, Stichtag und optional „Dataset vorher leeren"; **② Scoping** — Einzelfilter und
SoD-Regeln wie im normalen Assistenten; **③ Zeitpunkt & Bericht** — der Planungsdialog mit Startzeit, Org-Varianten
und optionalem Konsistenz-Bericht. Zum geplanten Zeitpunkt läuft die Kette: **Konvertierung nach CSV, Vorprüfung und
Laden** (genau wie beim normalen Import), danach die Auswertung und der Bericht. Das Dataset muss vorher nicht
geladen sein; das Ergebnis steht danach unter „Berechtigungskonzepte". Liegt der Importordner schon mit Dateien vor,
fragt „Daten ablegen" vor dem Ersetzen nach. **Direkt nach dem Ablegen** (bzw. beim Wählen eines vorhandenen Ordners)
prüft eine Namensprobe, ob alle Pflicht-Tabellen des Minimalsets da sind; fehlt eine, steht sie als Fehler in Schritt ①
und der Assistent geht nicht weiter — beim Extraktor-Paket darf der Benutzerstamm (USR02) fehlen. Auch „Planen"
lehnt einen unvollständigen Ordner ab, damit ein Fehler nicht erst nach dem Start auffällt.

**Vergleichen.** Checkbox je Dataset-Karte wählt bis zu zwei Datasets **innerhalb derselben
Mandant-Gruppe** aus — eine Karte = eine Checkbox, ein Vergleich eines Datasets gegen sich selbst
ist damit strukturell ausgeschlossen. Möglich ist das nur innerhalb **desselben Rulesets** —
Datasets, deren aktuell gewählter Lauf ein abweichendes Ruleset hat, werden gesperrt, sobald ein
Dataset gewählt ist (Dropdown-Wechsel wertet die Sperre neu aus). „Konzepte vergleichen" öffnet die
Vergleichsseite (s. u.); als **Basis** gilt der Lauf mit dem älteren Stichtag.

**Reiter „Einzelsystem“ / „Systemübergreifend“.** Oben auf der Startseite stehen zwei Reiter (wie überall: der aktive
Reiter ist größer). **Einzelsystem** ist die bisherige Ansicht. **Systemübergreifend** listet die gespeicherten
[systemübergreifenden SoD-Prüfungen](systemuebergreifend) (eine Karte je Prüfung mit Systemen, Ruleset, Datum und Zahl
der Befunde, Personen und Regeln; „Öffnen“, „Löschen“) und startet über „+ Neue systemübergreifende Prüfung“ den Ablauf.

(systemuebergreifend)=
## Systemübergreifende SoD-Prüfung

Prüft **dieselbe Person in zwei Systemen** (Datasets/Mandanten): Eine SoD-Regel gilt als verletzt, wenn die **Vereinigung** der
Treffer aus System A und System B alle Klauseln der Regel erfüllt — aber **kein einzelnes System** sie allein erfüllt. Ein
Konflikt innerhalb eines Systems ist ein normaler Einzelsystem-Befund und steht in dessen Läufen; hier erscheinen nur
Befunde, die **beide** Systeme brauchen. Grundlage sind die bereits materialisierten Treffer (ein Lauf je System, gleiches
Ruleset). Der Ablauf (Seite `cross.html`, Reiter wie überall):

1. **Systeme.** System A und B (verschieden) und je einen **Lauf** wählen (Standard: neuester). Die Auswahl zeigt zur Dataset-ID
   auch **Firma und Mandant** aus den System-Stammdaten (`T000`), damit sich das System erkennen lässt. Beide Läufe müssen dasselbe
   Ruleset haben. Wurde ein Lauf mit eingeschränkter Auswahl gerechnet, fehlen dessen nicht materialisierte Queries —
   dazu passende Befunde können nicht entstehen; das Ergebnis weist darauf hin.
2. **SoD-Filter.** Welche Regeln geprüft werden: Filter nach Bezeichnung (mit `*`) und Kritikalität, „alle (gefiltert)
   wählen“ / „Auswahl leeren“. Voreinstellung: alle Regeln.
3. **Nutzerabgleich.** Vorab muss sichergestellt sein, dass die Person in beiden Systemen erkannt wird. Die Gegenüberstellung
   zeigt Benutzer je System, **identische IDs**, per **Mapping verknüpfte** und die Differenzen **nur in A** / **nur in B**
   (durchsuchbar). Für abweichende Schreibweisen (Groß-/Kleinschreibung, Sonderzeichen) macht die Seite **Vorschläge**, die
   sich einzeln oder gesammelt übernehmen lassen. Das **Mapping** (ID in A → ID in B) lässt sich **als CSV exportieren**
   (bestehende Zuordnungen plus alle offenen A-Benutzer als Vorlage), extern ergänzen und **importieren** (Semikolon- oder
   Komma-CSV; „bestehende Zuordnung ersetzen“ optional) oder einzeln eintragen/entfernen. IDs, die im jeweiligen System nicht
   existieren, werden beim Import als ungültig gemeldet. Das Mapping gilt je Systempaar und bleibt gespeichert. Ein Mapping
   überschreibt die Gleichheit der ID.
4. **Prüfung.** Name vergeben, „Prüfung starten“. Das Ergebnis wird **getrennt von den Einzelsystem-Läufen** gespeichert und ist
   über die Startseite (Reiter „Systemübergreifend“) jederzeit wieder abrufbar.

**Ergebnis.** Kacheln (Befunde, Personen, Regeln, verknüpfte Personen, Benutzer ohne Gegenstück), die Tabelle **Je Regel** (Klick
filtert) und die **Einzelnen Befunde** mit Nutzer in A und B, Art der Zuordnung (identische ID/Mapping) und je Klausel, durch
welche Queries aus welchem System sie erfüllt ist — **mit den verursachenden Rollen und Profilen**: Zu jeder Query steht, welche dem
Nutzer zugewiesenen Rollen (zum Stichtag gültig) bzw. direkt zugewiesenen Profile sie **allein** erfüllen (gleiche Semantik wie
„verursachende Rollen“ im Einzelsystem, Grundlage ist die Evidenz-Phase der Läufe). Erfüllt kein einzelner Akteur die Query, steht
„Kombination mehrerer Rollen“. Die Tabelle **Verursachende Rollen und Profile** zählt je System, welche Rollen/Profile an wie vielen
Befunden und Regeln beteiligt sind; ein Klick filtert die Befunde. Fehlt in einem System die Evidenz (Lauf ohne Evidenz gerechnet),
weist die Seite darauf hin. Filter nach Nutzer-ID, **Export XLSX/CSV/PDF**, „Prüfung löschen“. Es erscheinen nur technische User-IDs.

**PDF-Bericht.** „Export PDF“ erzeugt einen Bericht im Querformat: Kopfblock (Unternehmen, Prüfungsanlass, Ersteller — optional über
„Kopffelder“; dazu System A/B mit Stichtag, Ruleset, Datum), **Zusammenfassung**, **Methode und Aussagekraft** (Definition,
Verknüpfung der Personen, Einschränkungen wie nicht materialisierte Queries oder fehlende Rollen-Evidenz), **Befunde je Regel**,
**Verursachende Rollen und Profile** je System (Top 15) und die **Einzelnen Befunde** mit Klausel-Evidenz (die ersten 300; alle
enthält der Export XLSX/CSV). Der Excel-Export enthält zusätzlich die Spalten „Rollen/Profile“ je System und ein Blatt
„Verursachende Rollen“. Beim Löschen eines Datasets (Bereinigen) werden dessen systemübergreifende Prüfungen und Mappings mit
entfernt.

## Konzeptvergleich

Eigene Seite (`compare.html`) zum **Vergleichen** zweier Läufe mit demselben Ruleset — bewusst
getrennt von der Auswertung: erst vergleichen, danach (im zweiten Schritt) gezielt auditieren.
Links steht die **Basis**, rechts der **Vergleichsstand**; „Richtung tauschen" vertauscht beide
(ein gesetzter Kategoriefilter wechselt dabei zwischen *Neu* und *Entfallen* mit).

Verglichen werden **SoD-Konflikte** (je User und Regel) und **Einzelfilter-Treffer** (je User und
Query). Jedes Finding landet in genau einer Kategorie:

| Kategorie | Bedeutung |
|---|---|
| **Neu** | nur im Vergleichsstand vorhanden |
| **Entfallen** | nur in der Basis vorhanden |
| **Verändert** | in beiden vorhanden, aber **anders begründet** — Kritikalität, Sleeping-Status, auslösende Rollen oder Profile weichen ab (z. B. dieselbe Verletzung entsteht jetzt über eine andere Rolle) |
| **Unverändert** | in beiden vorhanden und gleich begründet |

Einzelfilter-Treffer tragen keine weiteren Merkmale und sind deshalb nie *Verändert*.

**Exception-Vergleich.** Eine fünfte Kachel **„Exception geändert"** zeigt, bei wie vielen Findings die
**Exception-Entscheidung** (Kategorie und Begründung) zwischen den beiden Ständen abweicht. Sie
betrachtet nur Findings, die in **beiden** Läufen vorkommen — unabhängig davon, ob das Finding selbst
*Verändert* oder *Unverändert* ist (so sieht man z. B. ein unverändertes Finding, das im Folgejahr
anders bewertet wurde). Die Entscheidungen hängen am Dataset, nicht am Lauf. Eine fehlende
Entscheidung gilt als Standardkategorie ohne Begründung, damit „noch nicht automatisch kategorisiert"
keine Scheinabweichung ergibt. Die Kachel ist ein zusätzlicher Filter (kombinierbar mit Kategorie, Art
und User), die Einzelliste zeigt „Exception: Kategorie A → Kategorie B" (bei geänderter Begründung mit
Hinweis), die Tabelle „Je Regel / Filter" hat eine Spalte *Exception*, und beide Exporte enthalten
Kategorie und Begründung beider Stände. Die Exception-Werte werden nicht zwischengespeichert, sondern
bei jedem Aufruf frisch gelesen.

**Wiedervorlage — Entscheidungen übernehmen.** Der Button **„Entscheidungen übernehmen…"** überträgt die
Exception-Entscheidungen (Kategorie + Begründung) der **Basis** in das Dataset des **Vergleichsstands**,
z. B. vom Vorjahr ins neue Dataset, damit nur noch Neues und Abweichendes neu bewertet werden muss.
Zuerst erscheint eine **Vorschau** mit Zählern, geschrieben wird erst nach Bestätigung:

- Übernommen werden nur Findings, die in **beiden** Läufen vorkommen, und nur **ausdrückliche**
  Entscheidungen der Basis (nicht die Standardkategorie ohne Begründung).
- Standardmäßig nur **unverändert** vorhandene Findings; **anders begründete** Findings (Kategorie
  *Verändert*, die alte Entscheidung passt eventuell nicht mehr) nur auf ausdrücklichen Haken.
- Es werden nur **offene** Stellen gefüllt (Entscheidung fehlt oder ist noch die Standardkategorie ohne
  Begründung). Eine **abweichende vorhandene** Entscheidung des Vergleichsstands bleibt unberührt, außer
  man setzt „Auch abweichende vorhandene Entscheidungen ersetzen". Die Zähler zeigen je Gruppe
  „offen" und „mit abweichender Entscheidung".
- Basis und Vergleichsstand müssen in **verschiedenen** Datasets liegen. Übernommene Entscheidungen
  tragen die Herkunft (Quell-Dataset) und werden von der automatischen Kategorisierung nie überschrieben.
  Die Richtung folgt „Richtung tauschen".

Die vier Kacheln oben sind zugleich Filter (Klick setzt/löst die Kategorie). Darunter wählen die
Schalter **Alle / SoD-Regeln / Einzelfilter** die Art und das Feld die **User-ID** (Enter). Die
Tabelle **Je Regel / Filter** zeigt je Eintrag die Zahl in Basis und Vergleichsstand sowie die vier
Kategorien; ein Klick auf eine Zeile schränkt die Einzelliste darunter auf diese Regel bzw. diesen
Filter ein. Die Einzelliste lädt seitenweise nach („Mehr laden"). Die Zähler und die Tabelle
„Je Regel / Filter" gelten immer für den **gesamten** Vergleich, nur die Einzelliste folgt den Filtern.

**Export.** „Export XLSX" liefert zwei Blätter (*Je Regel-Filter* und *Findings*), „Export CSV" nur
die Findings — jeweils **alle** Zeilen, die zum aktuellen Filter passen (nicht nur die geladene
Seite). Es erscheinen nur technische User-IDs, keine Klarnamen; der Anonymisierungsschalter ist
daher nicht nötig. Die Berechnung eines Vergleichs wird kurz zwischengespeichert, damit Filter- und
Seitenwechsel schnell reagieren; die erste Berechnung kann bei großen Datenbeständen einige Sekunden
dauern.

## Banner

Oben links die Wortmarke, oben rechts der **Hell/Dunkel-Umschalter** (merkt sich die Wahl im
Browser), der **Anonymisierungs-Schalter** (s. u.), der Chip mit dem **aktiv angewendeten Ruleset**
des gerade angezeigten Laufs sowie zwei weitere **Status-Chips**: Verbindung zur Datenbank und der
Kontext **„N Datasets · M Läufe"** (aktualisiert sich nach jeder Aktion).

**Dataset-Filter.** Die Auswahl im Banner legt fest, **welches Dataset** die ganze Oberfläche zeigt: Läufe, Backups,
Auswahllisten in allen Dialogen, Import-Protokoll, Konsistenzchecks und Security-Sicht beziehen sich dann nur auf dieses
Dataset und seine Auswertungen. Wer auf der Startseite ein Dataset („Öffnen“) wählt, landet automatisch mit diesem
Filter in der Auswertung. Ein Wechsel öffnet den **neuesten Lauf** des gewählten Datasets. Der Eintrag **„Alle
Datasets“** hebt den Filter auf; auf der Startseite führt dorthin der Knopf **„Alle Datasets gemeinsam auswerten“**
(erscheint ab zwei Datasets). Der Filter wird im Browser gemerkt; beim Direktaufruf ohne Angabe gilt der zuletzt
benutzte Wert, sonst das jüngste Dataset. Ein neu importiertes Dataset wird sofort zum aktiven Filter.

**Sprache von Fehlermeldungen und Berichten.** Die Oberfläche folgt dem Sprachumschalter im Kopf der Seite
(Deutsch/Englisch). Dieselbe Sprache gilt auch für das, was der Server liefert: **Fehlermeldungen** (z. B. „Lauf … nicht
gefunden“) und die **Beschriftungen der Berichte** — Konsistenz-Report, Import-Evidenz, Import-Protokoll, One-Pager,
Exception-Mappe, Ergebnis-Übersichten, Vergleichs-Export und die systemübergreifende SoD-Prüfung (PDF, Excel, CSV).
Der Server erfährt die Sprache aus dem Parameter `?lang=de|en`, ersatzweise aus dem Header `X-Lang` bzw. dem Cookie
`iam_lang`, das die Oberfläche beim Sprachwechsel setzt (deshalb stimmt die Sprache auch bei Downloads per Link);
ohne Angabe gilt die Standardsprache aus den Stammdaten. Bewusst **nicht** übersetzt werden Inhalte, die aus den
Katalogen und Daten stammen: Texte der Konsistenz-Checks, Query-/Regel-/Risikobeschreibungen, Kategorien und
Begründungen, Tabellenbezeichnungen und technische Bezeichner (CSV-Spaltenköpfe der Ergebnis-Exporte bleiben englisch
und maschinenlesbar). Die Exception-Mappe wird positionsbasiert wieder eingelesen und akzeptiert die Blattnamen beider
Sprachen.

**Anonymisierung.** Ein einzelner, globaler Schalter (Chip „Namen sichtbar"/„Namen anonymisiert")
ersetzt echte Nutzernamen (aus USR02/ADRP) überall durch ein stabiles Pseudonym
(„Anonym-XXXXXX", je User-ID immer dasselbe) — die technische User-ID selbst bleibt unverändert,
Filter/Drilldowns/Exporte funktionieren unverändert weiter. Wirkt **serverseitig und global**
(anders als Sprache/Theme, die nur im Browser gemerkt werden): einmal umgeschaltet, zeigen alle
Ansichten **und** alle Exporte (CSV/Excel, inkl. der ausführlichen Nutzer-Aufschlüsselung) bis zum
nächsten Umschalten Pseudonyme — gedacht für Screenshots/Demos/Weitergabe, bei denen die Struktur
der Auswertung sichtbar bleiben soll, aber keine echten Namen. Betroffen sind alle Stellen, an
denen ein Nutzername angezeigt wird: Einzelfilter-Ergebnisliste (Spalte „Name"), Baum-Vollansicht,
User-Detailseite, Rollen-Detailseite (zugewiesene User sowie Ersteller/Änderer der Rolle) und die
entsprechenden Exporte. Die Findings-Tabelle (SoD-Ergebnisse) zeigt ohnehin nur die User-ID, keinen
Namen — dort gibt es nichts zu anonymisieren.

## 1 · Daten

| Befehl | Wirkung |
| --- | --- |
| **Import** | Öffnet den Import-Dialog: **ZIP hochladen** (`.txt`/`.csv` im ZIP) oder **vorhandener Ordner**. Startet den Import-Job (konvertieren → Schema → laden → prüfen). |

Optionen im Dialog: **Sprachen** (für sprachabhängige Texttabellen, Standard `DE,DEU,D`),
**Schema überspringen** (wenn Constraints/Indizes schon da sind), **Konvertierung überspringen**
(wenn bereits `.csv` vorliegen).

**Dataset-Name beim ZIP-/Ordner-Upload ist Pflicht** und muss **eindeutig** sein — wird nichts mehr
stillschweigend aus dem Dateinamen abgeleitet (Live-Fund 2026-10-11: ein leer gelassenes Feld
landete unbemerkt im bestehenden Dataset statt in einem neuen). Stimmt der eingegebene Name mit
einem bereits vorhandenen Dataset überein und ist „Vorher leeren" nicht angehakt, fragt die App vor
dem Senden explizit nach, ob die neuen Daten wirklich in dieses bestehende Dataset gemischt werden
sollen.

**„oder vorhandener Ordner" legt nie ein neues Dataset an** — das Dropdown zeigt ausschließlich
bereits unter `data/import/` liegende Ordner, gedacht zum Fortsetzen eines unterbrochenen Imports
oder erneuten Laden nach manuell ergänzten Dateien (Live-Fund 2026-10-12: „Ordner importieren"
statt „ZIP importieren" gedrückt, dabei unbeabsichtigt den einzigen vorhandenen Ordner erneut
geladen, weil keine andere Auswahl bestand). Ohne aktiven Resume-Zustand und ohne „Vorher leeren"
fragt die App auch hier vor dem Senden nach. Für ein **neues** Dataset immer den oberen
ZIP-/Ordner-Upload-Bereich nutzen.

**Nachlieferung (Add-on).** Fehlt dem Extrakt eine optionale Tabelle (z. B. `V_USERNAME` für die Klarnamen), kann sie
nachgeliefert werden: dasselbe Set (oder nur die neue Tabelle) erneut einspielen und **„Nachlieferung (Add-on)“** anhaken.
Der Import vergleicht jede angelieferte Tabelle über den **SHA-256-Hash der Quelldatei** (nicht über den Namen) mit dem, was
das Dataset aus früheren Importen schon kennt: **gleicher Hash** → bereits geladen, wird übersprungen; **neue Tabelle** →
wird geladen; **gleicher Name, anderer Inhalt** → der Import **stoppt** vor dem Laden und nennt die Tabellen (ein gewollter
Austausch läuft als normaler Import mit „Vorher leeren“). Geladen werden nur die Schritte der neuen Tabellen plus die
Abschluss-Schritte (Org-Level, Subtyp-Labels, GRANTS, Validierung). Tabellen aus Altimporten ohne gespeicherten Hash gelten
als „nicht vergleichbar“ und werden sicherheitshalber erneut geladen (harmlos, die Loader arbeiten idempotent). Das
Import-Protokoll führt die Lieferung als eigenen Eintrag („Nachlieferung“); die Nachweise der übersprungenen Tabellen werden
aus dem Vorgänger übernommen. Das Ziel-Dataset wählen Sie selbst (Namensfeld bzw. Ordner-Dropdown); es muss bereits existieren, sonst stoppt der Import mit einer Meldung (Schutz vor Tippfehlern). Nicht mit „Vorher leeren“ kombinierbar. Sind alle Tabellen schon geladen, meldet der Import
„nichts verändert“.

**Vorprüfung des Extrakts.** Bevor etwas geladen oder gelöscht wird, prüft der Import den Extrakt automatisch
(Schritt „Extrakt vorprüfen“): Pflichttabellen und -spalten, Trennzeichen, leere Tabellen, ungültige Datumswerte und
Datumswerte in einem nicht umgewandelten Format, unbekannte Benutzertypen, Kodierungsfehler. **Fehler stoppen den
Import** — der bestehende Graph bleibt dann unverändert (auch bei „Vorher leeren“); **Warnungen und Hinweise** erscheinen
im Importergebnis. Das Datumsformat des Benutzerstamms (z. B. `MM/TT/JJJJ`) wird beim Konvertieren automatisch auf
`TT.MM.JJJJ` umgeschrieben. Der Knopf **„Nur prüfen“** (Reiter „Vorhandener Ordner“) konvertiert und prüft, ohne
etwas zu importieren — sinnvoll für einen neuen Extrakt vor dem eigentlichen Import. Große Tabellen werden
stichprobenartig (Dateianfang) geprüft.

**Quellformat (SE16 oder KAAP-Extraktor-Paket).** Im ZIP-/Ordner-Upload und im Reiter „Vorhandener Ordner“ wählt das Feld
**„Quellformat“**, wie die Daten geliefert wurden. **„automatisch erkennen“** ist der Standard und genügt in der Regel:

- **SE16-Listenexport** (`.txt`, `|`-getrennt, fixbreit) — der bisherige Weg.
- **KAAP-Extraktor-Paket**: eine ZIP mit einem Ordner je Extraktionslauf, darin je Tabelle eine ZIP
  `<Präfix>_<TABELLE>_<NNNN>.ZIP` (große Tabellen in mehreren Teilen) mit einer UTF-8-Textdatei, Trennzeichen `#|#`,
  erste Zeile = Feldnamen, Datumswerte als `JJJJMMTT`. Der Import packt das Paket aus, nimmt nur die Tabellen, die er
  kennt (Protokolldateien, Bilder und fremde Großtabellen bleiben unberücksichtigt), führt Teile zusammen und
  schreibt die Datumswerte auf `TT.MM.JJJJ` um. Enthält das Paket mehrere Läufe, gewinnt je Tabelle der Lauf mit den
  meisten Spalten. Credential-Spalten werden wie sonst verworfen.
- **Fehlender Benutzerstamm:** Beim KAAP-Extraktor-Paket darf `USR02` fehlen — der Import läuft dann trotzdem, die Vorprüfung
  warnt aber ausdrücklich: Nutzertyp, Sperrstatus, Gültigkeit und letzte Anmeldung sind unbekannt, User entstehen nur
  aus den Rollen-/Profilzuordnungen, und Prüfungen nach Nutzertyp, Sperre oder Sleeping liefern keine Treffer. Im
  Import-Protokoll bleibt `USR02` als fehlende Pflichttabelle sichtbar.

(import-protokoll)=
### Import-Protokoll (Vollständigkeitsnachweis)

Der Befehl **Import-Protokoll** (Menü „Admin“, Gruppe „7 · Admin“ — neben dem Fehlerprotokoll) zeigt, **welche Daten wann importiert wurden und ob alles
vollständig in den Graphen übernommen wurde** — als Nachweis für die Prüfungsdokumentation. Es entsteht bei jedem
Import automatisch; ältere Importe lassen sich nachträglich nachweisen (s. u.). Je Dataset und Import zeigt die Seite:

- **Reiter:** Die Seite ist nach Themen gegliedert — *Übersicht* (Gesamtergebnis, Kacheln, Stammdaten), *Quelldateien*
  (Nachweis je Datei mit Erläuterung der Hinweise), *Kennzahlen* (Aufschlüsselungen) und *Nicht genutzt*.
- **Gesamtergebnis** (*OK*, *OK mit Hinweisen* oder *Abweichung*) mit **Status-Kacheln** je Status (OK, Hinweis,
  Abweichung, …).
- **Hinweise sind nummeriert:** Ein *Hinweis* heißt „kein Fehler, aber das Ergebnis weicht vom einfachen Quellvergleich
  ab und hat einen **bekannten, erklärbaren Grund**“ (z. B. Rollen, die nur in Zuordnungen vorkommen). Jede Zeile trägt
  eine Nummer **[1]–[9]**; die zugehörige Erläuterung steht **unter der Tabelle** und in **allen Exporten** (Excel: Blatt
  „Erlaeuterungen“, CSV: Spalten *hintNumber*/*hintTitle* plus Legende, PDF: Seite „Erläuterung der Hinweise“) —
  der Ausdruck ist damit ohne Rückfrage lesbar.
- **Kennzahlen-Kacheln** für **Nutzer, Rollen, Profile, Berechtigungen und Transaktionen** — die Zahlen werden
  nach dem Import **im Graphen gezählt** und, wo es eine passende Quelltabelle gibt, **gegen deren Zeilen** gehalten
  (z. B. Nutzer gegen `USR02`). Darunter die Aufschlüsselung (Nutzer nach Typ und Status, Rollen nach Einzel-/Sammel-/
  abgeleiteter Rolle, Profile, Beziehungen).
- **Stammdaten des Imports:** Import-Zeitpunkt und -Dauer, Quelle (ZIP-Name bzw. Ordner), Sprachen, **Stichtag**,
  die **System-Stammdaten aus `T000`** (Firma, Mandant, Ort, Währung, logisches System) und der Programmstand.
- **Nachweis je Quelldatei:** Datei, **Größe und SHA-256-Prüfsumme**, Quellzeilen, bewusst übersprungene Zeilen,
  der **Sollwert aus der Quelle** und das Graph-Ergebnis, dazu Status und Erklärung. **Alle** Tabellen des Extrakts
  sind erfasst: die genutzten mit Abgleich, die derzeit nicht ausgewerteten (ohne Loader) gesondert als „im Extrakt
  vorhanden, aber nicht ausgewertet“ — ebenfalls mit Prüfsumme. Die Tabelle lässt sich mit den Knöpfen **Alle / OK +
  Hinweis / OK / Hinweis / Abweichung** (jeweils mit Anzahl) filtern und über die Spaltenköpfe **auf- und absteigend
  sortieren** (Tabelle, Pflicht/optional, Quellzeilen, übersprungen, Soll, Graph, Status; nicht Bezeichnung, MB, SHA-256
  und Hinweis). Der Statusfilter „Abweichung“ ist rot, sobald es eine gibt. Ein **Hinweis**, der nur eine erwartete
  technische Abweichung erklärt (Nummern 1–4), trägt in der Status-Spalte zusätzlich ein grünes **OK** — die Daten sind
  vollständig; Hinweise mit Einschränkung (5–10) bekommen kein OK. Dasselbe gilt für die Tabellen im Reiter
  **Kennzahlen**: farbige Spaltenköpfe, feste Spaltenbreiten und das zusätzliche OK-Badge in der Status-Spalte; die Tabelle
  im Reiter **Nicht genutzt** hat dieselbe farbige Kopfgestaltung.
- **Rot nur bei einem echten Importproblem.** Eine **Abweichung** heißt: im Graph fehlt etwas gegenüber der Quelle. Alles
  andere ist höchstens ein **Hinweis**, auch eine Pflichttabelle, die laut Importoption fehlen darf (z. B. der
  Benutzerstamm `USR02` beim KAAP-Extraktor-Paket, Hinweis [10]). Der Gesamtstatus lautet dann „OK mit Hinweisen“.
- **Importverlauf:** über die Auswahl „Import“ lässt sich jeder frühere Import desselben Datasets ansehen.

**Wie der Abgleich rechnet.** Die Zuordnung *Quelltabelle → Verwendung* steht an **einer** Stelle
(`config/import_sources.json`, der Quellenkatalog); ein Test stellt sicher, dass jede von den Ladeskripten gelesene
Tabelle darin verzeichnet ist. Wo die Ladelogik Zeilen bewusst überspringt oder zusammenführt, wird der **Sollwert
direkt aus der Quelldatei nachgerechnet** — nach denselben Regeln wie der Loader (eindeutige Schlüssel ohne die
übersprungenen Zeilen). Beispiele: `AGR_USERS` hat mehr Zeilen als der Graph Zuordnungen, weil mehrere Zeilen
desselben Paares (verschiedene Gültigkeiten) zu **einer** Kante werden — der Nachweis zeigt, dass die Zahl der
eindeutigen Paare **exakt** der Kantenzahl entspricht; `TSTCT` ist eine Sprachtabelle mit mehreren Zeilen je
Transaktion. Hat der Graph **mehr** Knoten als die Quelltabelle (z. B. Rollen, die nur in Zuordnungen vorkommen, aber
nicht in `AGR_DEFINE` definiert sind), ist das ein **Hinweis** mit der Differenz; **weniger** Knoten als das Soll sind
eine **Abweichung**.

**Zusätzliche Prüfungen.** *Graph jetzt neu zählen* zählt den Graphen **jetzt** noch einmal und markiert jede
Kennzahl, die seit dem Import abweicht (der Graph wurde nach dem Import verändert). Wurde eine Quelldatei **nach
dem Import geändert** (Änderungszeit jünger als der Import), wird sie markiert; ihr Nachweis ist dann nur
eingeschränkt belastbar.

**Ältere Importe nachweisen.** *Quelldatei-Nachweis rekonstruieren* ermittelt Quellzeilen, verworfene Spalten,
Größe, Änderungszeit, Prüfsumme und Sollwerte aus dem **heutigen Inhalt des Importordners** und ergänzt damit den
neuesten Import. Die Graph-Zähler vom Importzeitpunkt bleiben unverändert (sie wurden damals gemessen); das
Protokoll vermerkt den Zeitpunkt der Rekonstruktion. Das dauert bei großen Extrakten einige Minuten (es werden
alle Dateien gelesen). Voraussetzung ist, dass der Importordner `data/import/<Dataset>` noch vorhanden ist.

**Export.** *Export Excel* (Standard) erzeugt eine Arbeitsmappe mit den Blättern **Protokoll** (Stammdaten und
Gesamtergebnis), **Kennzahlen**, **Quelldateien**, **Nicht genutzt** und **Importverlauf**; *Export PDF* ein
Querformat-Dokument mit Stammdaten, Kennzahlen-Kacheln und Quelldateien samt Prüfsumme; *Export CSV* den
Dateinachweis zur Weiterverarbeitung. Im Aufklappbereich „Kopffelder für den Export“ lassen sich Unternehmen,
Prüfungsanlass und Ersteller eintragen. Die Bezeichnungen im Export sind deutsch.

## 2 · Auswertung

| Befehl | Wirkung |
| --- | --- |
| **Neuer Lauf** | Öffnet das Parameter-Formular und startet Materialisierung + SoD-Auswertung. |

### Nutzertyp-Profil

Welche Benutzer in die Auswertung eingehen:

| Profil | Bedeutung |
| --- | --- |
| **all** | alle Benutzertypen, inkl. gesperrte. |
| **dialog-service** | Dialog + Service (A/S), inkl. gesperrte. |
| **dialog-active** | Dialog + Service **und nicht gesperrt** — die audit-relevante Sicht. |
| **dialog-only** | nur Dialog (A). |

> Benutzertyp und „gesperrt" sind zwei getrennte Achsen: A/S sagt nichts über aktiv/gesperrt aus.
> `dialog-active` kombiniert beides.

### Org-Profil

Ob die Auswertung auf Organisationsebenen (z. B. Buchungskreis) eingeschränkt wird:

| Modus | Bedeutung |
| --- | --- |
| **Standard** | keine Org-Einschränkung — *„kann der Benutzer die Funktion überhaupt?"* |
| **Übergreifend** | zählt nur, wenn die Berechtigung den vollen Bereich (`*`) trägt. |
| **Gefiltert** | je Org-Feld eine Bedingung (UND/ODER/Bereich) — über Profile vorkonfiguriert. |

> Die Org-Filterung wirkt über **alle** Org-Ebenen (Buchungskreis `BUKRS`, Werk `WERKS`, Einkaufsorg
> `EKORG`, Verkaufsorg `VKORG`, …, aus USORG) **und Kombinationen** (z. B. Buchungskreis *und*
> Einkaufsorg). Bewertet werden die **echten Berechtigungswerte** der Nutzer (aus den Rollen-/
> Profil-Auths), nicht SU24-Vorschläge. Der gewählte Modus/Filter wird am Lauf protokolliert.

#### „Übergreifend“ im Detail

„Standard“ fragt: *kann der Benutzer die Funktion überhaupt?* „Übergreifend“ fragt strenger: *kann er sie **uneingeschränkt**,
also in allen Organisationseinheiten?*

- **Org-Felder** (aus USORG; ohne USORG gilt die mitgelieferte Standardliste) müssen in der Berechtigung ein **echtes `*`**
  tragen. Ein Benutzer, der nur Buchungskreis `1000` hat, zählt hier nicht; ein Benutzer mit `*` zählt. Ist das Org-Feld gar nicht
  belegt, zählt er ebenfalls nicht (in „Standard“ schon).
- **Alle anderen Felder** (Aktivität, Programmname, Berechtigungsgruppe …) werden wie in „Standard“ geprüft.
- **Bestimmend ist der Modus, nicht die Schreibweise in der Query:** Bei Org-Feldern verlangt „Übergreifend“ immer ein echtes `*`,
  gleich ob in der Query `*`, `$` oder `$*` steht.
- **Es laufen nur Queries mit mindestens einem Org-Feld.** Ohne Org-Bezug gibt es keine „übergreifende“ Frage; solche Queries werden
  in dieser Variante nicht ausgewertet und nicht angezeigt. Bei **SoD-Regeln** hat das zur Folge: Besteht eine Klausel nur aus
  Queries ohne Org-Bezug, kann die Regel in dieser Variante nicht verletzt werden.
- Das Ergebnis ist immer eine **Teilmenge** von „Standard“.

| Benutzer hat im Org-Feld … | Standard | Übergreifend |
| --- | --- | --- |
| `*` | zählt | zählt |
| `1000` | zählt | zählt **nicht** |
| `1000`–`2000` (Bereich) | zählt | zählt **nicht** |
| (Feld nicht belegt) | zählt | zählt **nicht** |

**Typische Verwendung:** die Audit-Frage *„Wer hat diese Berechtigung ohne Org-Einschränkung?“* — meist eine deutlich kürzere Liste
und damit gut zum Priorisieren. Am besten „Standard“ und „Übergreifend“ in **einem Schritt** anlegen (Mehrfachauswahl im Dialog „Neuer
Lauf“) und die Ergebnisse vergleichen.

**Grenze:** Gruppen- und Typfelder wie `BRGRU`, `BLART`, `BEGRU` oder `VGRUP` sind keine Org-Felder. „Übergreifend“ unterscheidet
dort nicht; sie werden wie in „Standard“ geprüft.

### Einzelfilter-Umfang

Welche Queries des Rulesets die Materialisierung überhaupt betrachtet (`(:User)-[:MATCHES]->(:Query)`
— die Grundlage sowohl der SoD-Auswertung als auch der Einzelfilter-Ansicht/-Übersicht):

| Modus | Bedeutung |
| --- | --- |
| **Alle Einzelfilter + SoD** (Standard) | materialisiert **jede** Query des Rulesets, auch solche, die in keiner SoD-Regel als Klausel verbaut sind. |
| **Nur SoD-relevante Einzelfilter** | beschränkt die Materialisierung auf genau die Queries, die die SoD-Regeln dieses Rulesets tatsächlich brauchen — schneller, aber die Einzelfilter-Ergebnisse/-Übersicht zeigen dann nur diese (ruleset-abhängige) Teilmenge. |

> „Alle" berechnet spürbar mehr Queries als „Nur SoD-relevant" und dauert entsprechend länger —
> bei einem Katalog mit deutlich mehr Einzelfiltern als SoD-Klauseln ein Vielfaches. Der Mehraufwand
> fällt nur beim **ersten** Lauf je Stichtag an: „Materialisierung überspringen" (s. u.) nutzt bei
> Wiederholungsläufen das bereits berechnete Zwischenergebnis weiter. Welche Queries als „SoD-
> relevant" gelten, hängt vom jeweiligen Ruleset ab (z. B. andere Zahl bei einem anderen
> Filterset) und wird am Lauf gespeichert (`queryScope`) — Einzelfilter-Auswahl/-Übersicht eines
> Laufs zeigen immer genau die Queries, die in **diesem** Lauf tatsächlich materialisiert wurden.

### Voreinstellung (statt „Einzelfilter-Umfang"/Nutzertyp-Profil/Sleeping)

Neben dem groben „alle/nur SoD-relevant"-Umfang oben lässt sich der nächste Lauf auch auf ein
**gezielt gewähltes Subset** an Einzelfiltern und/oder SoD-Regeln einschränken — **und** dabei
gleich **Nutzertyp-Profil** und **Sleeping (Tage)** mitbestimmen — über das Feld **„Gespeicherter
Scope"** im Formular. Zwei Quellen speisen diese Voreinstellung, mit fester Priorität:

1. **Ein gespeicherter Scope** (Auswahl im Dropdown) — angelegt über die Admin-Seite **„Scope"**
   (s. u.), wiederverwendbar über beliebig viele Läufe/Datasets desselben Rulesets hinweg.
2. **Eine Ad-hoc-Auswahl aus der geführten Auswertung** (Assistent, Schritt „Scoping", Stufe
   „SoD-Regeln") — gilt nur für die laufende Sitzung, verschwindet beim Neustart des Assistenten.
3. Ist beides leer, bleiben „Einzelfilter-Umfang", Nutzertyp-Profil und Sleeping wie gewohnt
   eigene, frei editierbare Felder (heutiges Standardverhalten).

Ist eine der beiden Quellen aktiv, ersetzt eine Zusammenfassungszeile den „Einzelfilter-Umfang"-
Umschalter **und** blendet die eigenen Felder für Nutzertyp-Profil/Sleeping aus — die
Voreinstellung bestimmt alle drei. Zwei Auswertungsarten ergeben sich automatisch aus der
Einzelfilter-/SoD-Auswahl: **nur Einzelfilter** (keine SoD-Regel dabei) materialisiert
ausschließlich diese Einzelfilter und überspringt die SoD-Auswertung komplett („Can-Do"); sind
**auch SoD-Regeln** ausgewählt, materialisiert der Lauf nur deren Klausel-Queries (statt aller
SoD-relevanten Queries des Rulesets) und wertet nur diese Regeln aus.

**Scope im Assistenten vorbelegen:** Im Assistenten-Schritt „Scoping" lädt das Dropdown **„Gespeicherten
Scope laden"** ein Scope-Profil als Vorauswahl — Einzelfilter, SoD-Regeln, Nutzertyp-Profil und
Sleeping-Tage sind danach bereits angehakt und bleiben anpassbar.

**Zwei Wege durch den Assistenten:**

1. **Schritt für Schritt** — mit **Weiter/Zurück** (ab Schritt ④ in einer Leiste unter dem Stepper)
   durch Konsistenz, SoD und Root-Cause. Für SoD/Root-Cause braucht es einen geöffneten Lauf; fehlt
   er, bietet die Leiste „Lauf mit Scoping starten…" an.
2. **Alles auswählen, dann in einem Zug berechnen** — im Scoping „Gesamtlauf starten / planen…":
   öffnet „Neuer Lauf" mit der Auswahl als Voreinstellung. Mit **„Zeitgesteuert starten"** wird der
   Lauf (auch mehrere Org-Varianten) auf dem Server vorgemerkt und zum gewählten Zeitpunkt gestartet,
   z. B. über Nacht — der Browser muss nicht offen bleiben. Vorgemerkte Läufe stehen oben im
   Dialog und lassen sich abbrechen. Optional legt der Server **nach dem Lauf den Konsistenz-Bericht**
   (CSV oder PDF mit Kopfblock) ab; er steht im selben Dialog unter „Erzeugte Berichte" zum
   Download (Ablage lokal unter `backups/reports/`).

   **Import als erste Phase.** Liegen die Daten schon unter `data/import/<Dataset>`, lässt sich auch der
   **Import (Schritt ①)** zeitgesteuert ausführen: im Dialog „Import (Schritt ①) zuerst zeitgesteuert ausführen"
   anhaken (Quellformat wählen, optional „Dataset vorher leeren"). Bequemer ist die eigene Funktion
   **„Geführter Import (zeitgesteuert)"** (siehe unten). Zum Zeitpunkt laufen die Phasen nacheinander; bricht eine ab,
   startet die Auswertung nicht.

   **Fortsetzen ab der Phase.** Eine vollständig durchgelaufene Phase wird nicht wiederholt: „Fortsetzen" macht bei
   der ersten nicht abgeschlossenen Phase weiter, und zwar mit deren eigenem Checkpoint (Import ab dem letzten
   Ladeschritt, Auswertung ab dem gespeicherten Lauf-Stand). Ist der Import fertig und die Auswertung scheitert,
   läuft also nur die Auswertung erneut.

   **Zeitplan-Protokoll (Bild).** Der Knopf „Zeitplan-Protokoll (Bild)…" im Dialog zeigt je Kette die Phasen als Grafik
   mit Status (offen/läuft/fertig/Fehler/abgebrochen), Start, Ende, Dauer, Versuchen und der Fehlermeldung. „Als Bild
   speichern (PNG)" legt sie als Datei ab; „Fortsetzen" bzw. bei einer noch wartenden Kette „Jetzt starten" setzt die
   Kette fort. Das Protokoll liegt unter `data/logs/chains/` und **überlebt einen Neustart** des Backends: eine zum
   Zeitpunkt nicht mehr laufende Kette steht dort als „unterbrochen (Neustart)" und lässt sich fortsetzen. Der
   wartende Plan selbst liegt weiterhin nur im Speicher — nach einem Neustart startet er nicht von allein, sondern
   erst per „Jetzt starten".

### Weitere Parameter

- **Stichtag** — Bewertungsdatum (Rollen-Gültigkeit + Sleeping). **Keine Eingabe mehr**, sondern
  eine Eigenschaft des gewählten Datasets (= Downloaddatum der SAP-Extrakte): wird beim
  Erst-Import automatisch aus den Dateizeitstempeln der Extrakte ermittelt und nur angezeigt;
  eine bewusste Korrektur läuft über „ändern…" neben der Anzeige und wirkt **global** auf alle
  künftigen Läufe/Checks dieses Datasets, nicht nur den nächsten.
- **Sleeping (Tage)** — Schwelle „kein Logon seit X Tagen" (Standard 180), frei wählbar.
- **Mindest-Kritikalität** — `alle` · ab `medium` · ab `high` · ab `critical` · nur `very-critical`.
- **Materialisierung/Ruleset-Laden überspringen** — Beschleuniger für Wiederholungsläufe.

## 3 · Ergebnisse

Gruppen mit mehreren Befehlen (hier sowie unter „Admin") klappen als **Menü** auf — Klick auf die
Gruppe öffnet eine Liste der Befehle, Klick daneben oder auf einen Befehl schließt sie wieder
(verhält sich wie ein gewohntes Anwendungsmenü statt nebeneinanderliegender Buttons).

| Befehl | Wirkung |
| --- | --- |
| **Aktualisieren** | lädt Läufe, Datasets, Backups neu. |
| **Evidenz** | berechnet VIA_ROLE/VIA_PROFILE + intra/inter für den aktiven Lauf nach — seit Evidenz-Perf standardmäßig Teil jedes neuen Laufs, dieser Befehl ist nur noch für ältere Läufe ohne Evidenz oder nach „Evidenz überspringen" im Lauf-Formular nötig. |
| **Export CSV/PDF/…** | Exportiert **exakt die gerade sichtbare Ansicht** — Beschriftung und Format wechseln automatisch: Findings, Matches und Nutzerliste (jeweils echte Tabellen) gehen als **CSV**, mit denselben aktiven Filtern/derselben Sortierung wie auf dem Bildschirm; ohne aktive Filter der komplette Lauf. Rollen-Detail und Root-Cause (keine flache Tabelle) gehen als **PDF** über den Browser-Druckdialog („Als PDF speichern"). Findings-Export enthält auch die Regel-**Bezeichnung** (nicht nur die ID). In der **Einzelberechtigungen-/SoD-Übersicht** öffnet der Befehl stattdessen einen Dialog mit drei Formaten: **CSV**, **Excel** (native `.xlsx`, dezent eingefärbte Tabellenköpfe) und **ausführliches Excel** — Letzteres faltet je Zeile (Query bzw. SoD-Regel) die betroffenen Nutzer (ID/Name/Typ/Status) über Excels Gliederungs-/Gruppierungsfunktion darunter auf (eingeklappt, per Klick auf das „+" am linken Rand aufklappbar) und je Nutzer wiederum eine zweite, verschachtelte Ebene mit der/den belegenden Rolle(n)/Profil(en) — bei Einzelfiltern zusätzlich mit dem abgedeckten Berechtigungsobjekt bzw. der TCode-Prüfung. Bei sehr vielen Treffern (>200 Nutzer je Query) wird diese Rollen-/Objekt-Aufschlüsselung aus Performance-Gründen übersprungen (Hinweiszeile statt Daten; die Nutzerliste selbst bleibt vollständig) — für diese Fälle bleibt der interaktive Root-Cause je einzelnem User die Quelle. |
| **Einzelberechtigungen** | Übersicht: **jede** Query mit mindestens einem Treffer in diesem Lauf (innerhalb des am Lauf gewählten Einzelfilter-Umfangs, s. „Neuer Lauf"), mit Kritikalität und Anzahl matchender User. Kachel oben zeigt die **distinkte** Gesamtzahl betroffener User über alle Zeilen (kein Aufsummieren der Einzelzeilen, da ein User meist mehrere Queries matcht). Klick auf eine Zeile springt in die normale Einzelfilter-Ansicht, gefiltert auf genau diese Query. |
| **SoD-Regeln** | Dieselbe Übersicht für SoD-Regeln (Anzahl verletzender User statt matchender, Kachel entsprechend). Klick springt in die normale Findings-Ansicht, gefiltert auf diese Regel. |

Im Hauptbereich: **KPI-Kacheln** (s. u.), **Läufe-Liste** (Klick = Lauf laden; jede Karte zeigt
Bezeichnung, Stichtag und Erstellungs-Datum/-Zeit) und die **Ergebnistabelle** (Findings oder
Matches, je nach Ergebnistyp — s. u.).

### Filter

Links in der Sidebar: **Nutzertyp** (Ankreuz-Dropdown — A/B/S/C/L = Dialog/System/Service/
Communication/Reference), **User**, **Einzelberechtigung** und **SoD** — beide zeigen **ID +
Bezeichnung** (Kurzbezeichnung, falls gepflegt, sonst die Langbezeichnung); die ID steht
**voran**, damit sie bei langen Bezeichnungen nicht durch die feste Dropdown-Breite abgeschnitten
wird. Auswahl wendet über „Filtern" an bzw. sofort bei Klick auf eine User-Zelle in der
Findings-Tabelle. Ist ein **User** gewählt, schränken sich **Einzelberechtigung**- und
**SoD**-Dropdown automatisch auf das für ihn tatsächlich Gefundene ein (kaskadierender Filter)
statt immer den vollen Katalog/alle Lauf-Regeln zu zeigen. **Einzelberechtigung**/**SoD** zeigen
außerdem von sich aus nur das, was für **diesen Lauf** tatsächlich in Frage kam: lief der Lauf
mit einer Katalog-Auswahl/Voreinstellung (s. „Voreinstellung" oben), stehen nur die dabei
gewählten Einzelfilter bzw. SoD-Regeln zur Auswahl — nicht der gesamte Ruleset-Katalog.

Über der Ergebnistabelle, in einer eigenen Zeile: **Kritikalität** (very-critical…low) immer,
**Ergebnistyp** (`alle` / `Einzelfilter` / `SoD`) **nur außerhalb der Einstiegstabelle** (s. u.)
und — nur bei Ergebnistyp „alle" — **Sleeping** (`alle` / `nur sleeping` / `nicht sleeping` /
`unbekannt`) sowie **Gesperrt** (`alle` / `gesperrt` / `nicht gesperrt`) als farbige Klick-Buttons
(Pills), wirken sofort. Die **Kritikalität** gilt bei Ergebnistyp „Einzelfilter" für die Kritikalität der **Query** (und schränkt auch das Query-Dropdown ein), bei „SoD" für die der **Regel**. Bei „nur sleeping"/„nicht sleeping" erscheint zusätzlich eine
**Tage-Schnellwahl** (`Lauf-Standard` / `90` / `180` / `360`) — weicht sie vom beim Lauf gesetzten
`sleepDays`-Fenster ab, rechnet der Filter live gegen das Logon-Datum statt gegen den beim Lauf
materialisierten Wert (funktioniert nur, wenn TRDAT im Extrakt vorhanden ist). Bei „gesperrt"
erscheint zusätzlich der **Sperrgrund** (`alle` / `Fehlanmeldungen` / `Admin (lokal)` /
`Admin (global)`, aus dem UFLAG-Bitfeld) — wirkt nur für Läufe, die gesperrte User nicht bereits
beim Materialisieren ausgeschlossen haben (Nutzertyp-Profil ohne „nicht gesperrt", s. o.), sonst
fehlen deren Findings von vornherein. Rechtsbündig in derselben Zeile: der **Tabelle/Balken/Baum-
Umschalter** — unabhängig von den Sidebar-Filtern, folgt nur `Ergebnistyp` (SoD/Einzelfilter):
- **Balken**: eine Zeile je SoD-Regel bzw. Einzelfilter, Balkenlänge = betroffene Nutzerzahl,
  Farbe = Kritikalität. Klick springt in die gefilterte Tabellenansicht.
- **Baum**: dieselben Zeilen, aber auf-/zuklappbar (Akkordeon, pro Ebene immer nur ein
  Geschwisterzweig offen) — Klick faltet die betroffenen User auf, Klick auf einen User faltet
  die belegende(n) Rolle(n)/das direkt zugewiesene Profil auf. Klick auf einen User- bzw.
  Rollen-Chip öffnet ein Overlay mit dessen Stammdaten. Zusätzlich eine **Vollansicht** (Cytoscape-
  Graph für genau den aufgeklappten Pfad, mit Farblegende und Zoom-Slider/Vollbild wie die
  Root-Cause-Seite).
- **Rollen** (nur bei genau einer gewählten Einzelberechtigung): zeigt die **verursachenden Rollen** — Rollen und
  Sammelrollen, die einem betroffenen Nutzer am Stichtag des Laufs zugeordnet sind und die Berechtigung **für sich
  allein** erfüllen. Je Rolle ein Balken mit der Zahl betroffener Nutzer, darunter eine Tabelle mit „direkt zugewiesen“,
  „über Sammelrolle“ und den häufigsten Sammelrollen; Klick auf eine Rolle öffnet ihre Stammdaten. Nutzer, die die
  Berechtigung erst aus mehreren Rollen oder über ein direkt zugewiesenes Profil erhalten, sind **nicht abgedeckt**
  und werden gesondert ausgewiesen („X von Y Nutzern …“).

„Einzelfilter" zeigt die **Matches-Tabelle** („wer matcht welche Query") auch **ohne** vorher eine
konkrete Einzelberechtigung in der Sidebar zu wählen — dann für alle Queries, sonst nur für die
gewählte.

**Einstiegstabelle.** Ist **kein** Filter aktiv (frisch geladener Lauf bzw. „Zurücksetzen"), zeigt
die letzte Spalte **Sleeping** statt **Root-Cause** — bei (potenziell hunderten) ungefilterten
Findings lohnt der Root-Cause-Absprung pro Zeile noch nicht. Sobald irgendein Filter greift (User,
Regel, Kritikalität, Nutzertyp), wechselt die letzte Spalte zu **Root-Cause**.
„SoD"/„alle" zeigen die **Findings-Tabelle**. Ein aktiver Filter erscheint zusätzlich als Chip mit
„zurücksetzen".

Die **Ergebnistyp-Pillzeile** („alle"/„Einzelfilter"/„SoD") ist immer sichtbar, auch in der
Einstiegstabelle — ein Klick auf „Einzelfilter" zeigt dann **alle** Einzelfilter-Treffer des Laufs
über alle Queries hinweg (Matches-Tabelle), begrenzt auf die ersten 500 (analog zum „TOP 500" bei
den Findings — bei mehreren tausend Treffern wäre eine ungekappte Abfrage sonst spürbar langsam).
Für eine vollständige, ungekappte Übersicht ohne Root-Cause-Absprung je Zeile die **Balken**- oder
**Baum**-Ansicht nutzen (nutzt `/queries/summary` bzw. `/sodrules/summary`, unabhängig von der
500er-Grenze der Tabellenansicht).

### Nutzerzentrische Auswahl: KPI-Kacheln, verursachende Rollen

Sobald ein **User** gefiltert ist, ersetzt eine **Stammdaten-Kachel** (UserID · Name · Typ ·
Status, über `GET /users/{id}`) die KPI-Kachel an der Stelle, an der sonst nichts Drittes stünde.
Wählt man zusätzlich eine **Regel** (z. B. über den Root-Cause-Zugang, s. u.), bleibt der
User-Filter erhalten und ein Chip **„Regel: …"** erscheint oben über den KPI-Kacheln (additiver
Drill-down: erst Nutzer, dann Nutzer **und** Regel — nicht exklusiv).

Sind **User und Regel zusammen** gesetzt (genau ein Finding), erscheint unter den KPI-Kacheln ein
eigenes Feld **„Verursachende Rollen/Profile"** — die Rollen/Profile, die laut Evidenz
(`VIA_ROLE`/`VIA_PROFILE`) diesen Konflikt auslösen, plus ein eigener **Root-Cause**-Button (s. u.).
Ohne berechnete Evidenz (Ribbon „Evidenz" nicht ausgeführt) erscheint dort ein Hinweis statt der
Liste.

### Root-Cause

Sowohl die **Findings-Tabelle** (SoD) als auch die **Matches-Tabelle** („wer matcht", Einzelfilter)
haben pro Zeile einen **„Root-Cause"**-Button. Er wechselt (kein Dialog/Overlay, wie die
Findings-/Konsistenzcheck-Ansicht) auf eine **eigene Seite** mit „← zurück" — oben die gesuchte
**Query bzw. SoD-Regel** mitsamt ihrer Kurz-/Langbezeichnung (aus dem bereits geladenen
Queries-/SoD-Cache, keine neue Anfrage), darunter der allgemeine Erklärtext und gruppiert **pro
Berechtigungsobjekt** der Query (Überschrift mit Klammerzusatz „(Berechtigungsobjekt-Prüfung)",
analog „S_TCODE (TCode-Prüfung)") — bei einer SoD-Regel zusätzlich **pro Klausel** (für die
tatsächlich vom User gematchte Query dieser Klausel, Block-Überschrift zeigt zusätzlich deren
Bezeichnung): je Objekt zunächst die **Anforderung** — `FELD (UND/ODER): Wert1, Wert2, …` —,
darunter die **Rolle(n)/Profil(e)**, die genau dieses Objekt mit welcher konkreten Authorization
erfüllen; der jeweils tatsächlich zutreffende Wert (bzw. `*`/ein abdeckender Bereich) ist darin
grün hervorgehoben — auf einen Blick erkennbar, **warum** eine Zeile matcht, ohne Anforderung und
Werte manuell zu vergleichen. Anders als die Evidenz (die nur „welche Rolle" zeigt) macht das
sichtbar, wenn **verschiedene Objekte/Klauseln durch verschiedene Rollen** gedeckt werden — der
eigentliche Root-Cause, nicht nur der Träger des Konflikts.

Ein Umschalter **„ohne technische" / „alle (inkl. technisch generierte)" / „nur generierte Rollen"**
über der Ergebnisliste steuert, welche Akteure gezeigt werden. **„ohne technische"** (Default)
blendet SAP-generierte Profile aus: ein direkt zugewiesenes Profil gilt als „technisch", wenn
irgendeine Rolle im Datenbestand dieses Profil erzeugt (Role-`HAS_PROFILE`, unabhängig vom
betrachteten User) **oder** der Name mit `T-` beginnt (Namens-Fallback für „verwaiste" generierte
Profile, deren erzeugende Rolle im Extrakt nicht mehr existiert — die Berechtigung bleibt laut
`UST04` trotzdem aktiv, daher bewusst **nicht** verborgen, sondern mit Hinweistext versehen).
**„alle"** zeigt zusätzlich diese technischen Profile. **„nur generierte Rollen"** zeigt die
**Laufzeitsicht**: nur Rollen, die über ihr **generiertes Profil** tatsächlich aktiv sind (das, was
in `UST04` zieht) — reine Design-Zeilen ohne Profil-Deckung (D4-Divergenz) fallen weg —, **plus**
direkt zugewiesene Profile (z. B. `SAP_ALL`), damit kein kritischer Direktzugriff aus dem Bild
fällt. Ein Zähler bzw. Hinweis zeigt, wie viele Zeilen aktuell ausgeblendet sind.

Die Graph-Ansichten haben außerdem einen **Vollbild**-Button und einen **Zoom-Regler** am rechten
Rand für schnelles Rein-/Rauszoomen.

**Ansicht Tabelle · Pfadgraph · Radial.** Über der Ergebnisliste schaltet ein zweiter Umschalter
zwischen der **Tabelle** (Default, mit allen Anmerkungen unten) und zwei **Graph-Darstellungen
derselben Daten** um. Der **Pfadgraph** zeigt den Weg **User → Regel → Klausel → Query →
Berechtigungsobjekt → Rolle/Profil** als Baum von **links nach rechts** (so liegen auch breite
Beschriftungen nebeneinander in einer Ebene; das gilt ebenso für die Baum-Vollansicht und die
Security-Pfade); die **Radiale** Ansicht setzt
den User ins Zentrum und legt die Ursachen ringförmig nach außen. Jeder Akteur (Rolle/Profil) wird
dabei **unabhängig vom Profil-Filter nur einmal** gezeigt, auch wenn er mehrere Objekte/TCode-
Prüfungen einer Query trägt — der Graph wird dadurch zum DAG (mehrere Objekt-Knoten zeigen auf
denselben Akteur-Knoten), statt eine Rolle je Objekt zu wiederholen und dadurch mehr Verantwortliche
vorzutäuschen, als es tatsächlich gibt. Berechtigungsobjekte und die TCode-Prüfung erscheinen dabei
als eigene, farblich unterschiedene Kästchen, weiterhin **mit** Objekt-/TCode-Bezeichnung und den
konkreten Anforderungswerten im Label (z. B. `TCD=SU01,SU10,…`) — Farben unterscheiden Regel/Klausel/
Query/TCode-Prüfung/Berechtigungsobjekt/Rolle/Profil (Rolle und TCode-Prüfung bewusst deutlich
verschieden, Magenta vs. Blau); **technische/generierte** Profile sind gestrichelt und blasser,
**verwaiste** rot umrandet; **UND/ODER** stehen an den Kanten (braucht der User *alle* oder *eine*
Voraussetzung). Der „ohne technische"-Filter wirkt auch hier. Alle Objekt→Rolle/Profil-Kanten
(„CONTAINS") sehen **einheitlich** aus — ob eine Rolle das Objekt über ihre eigene Definition oder
über ihr generiertes Profil (bzw. eine enthaltene Sammelrolle) erfüllt, steht **nur** im
Hover-Tooltip der jeweiligen Kante, nicht mehr als eigener Kantenstil: eine frühere rote gestrichelte
Extra-Kante dafür wirkte bei mehrfach zutreffenden (dedupten) Rollen wie ein unübersichtliches
Kantengewirr, ohne dass der Unterschied selbsterklärend war (Nutzer-Fund). Hover zeigt auf Knoten
wie auf Kanten Details (technisch/eigene Definition/via Profil/via Rolle/konkrete Feldwerte). Die
Graph-Ansicht ergänzt die Tabelle für den Überblick — für den lückenlosen Wert-für-Wert-Abgleich
(grün hervorgehobene Treffer, D4-Divergenz-Link) bleibt die Tabelle die Detailsicht.

**Klick auf einen Knoten** führt — je nach Typ — direkt zur passenden Ansicht statt nur den Pfad
hervorzuheben: **User** → auf diesen User gefilterte Ergebnisliste, **Query** → Ergebnisliste
„wer matcht" dieser Query, **Rolle** → Rollen-Detailseite; bei allen anderen Knotentypen (Regel,
Klausel, Objekt-/TCode-Kästchen) bleibt es beim Pfad-Hervorheben (Rest ausgegraut). **Rechtsklick**
auf einen Knoten mit mehr als einer sinnvollen Aktion öffnet stattdessen ein Kontextmenü — bei Query
und SoD-Regel z. B. sowohl „Ergebnis anzeigen" als auch „Details (Masterdata)"; Letzteres öffnet das
Query Management in einem neuen Tab mit bereits ausgewähltem Ruleset und Eintrag. Beim **User**-Knoten
bietet das Kontextmenü zusätzlich zu „User-Auswertung anzeigen" (gefilterte Ergebnisliste) den Eintrag
**„User-Detail"** — öffnet die Nutzer-Detailseite (s. u.). „Einpassen"
zentriert die Ansicht, auch bei aktivem Vollbild klickbar (Fit-/Vollbild-Knopf liegen dafür
innerhalb des Graph-Canvas, nicht in der Werkzeugleiste darüber — sonst wären sie im Vollbild
unerreichbar).

**User-Detailseite.** Eigenständige Ansicht (kein Overlay). Erreichbar per **Klick auf den User** in den
Ergebnistabellen, per Rechtsklick auf den User-Knoten im Root-Cause-Graph, über **Ergebnisse › Nutzer-Detail**
oder über das Feld **Nutzer-Detail** in der linken Filterleiste direkt unter dem User-Dropdown (Suche nach
User-ID oder Name mit Vorschlägen; bei offener Seite öffnet auch die Auswahl im User-Dropdown direkt die
Details). Oben stehen **KPI-Kacheln**: Anzahl der Einzelfilter-Treffer, Anzahl der SoD-Verstöße und je
vorkommender Kritikalitätsstufe die Anzahl (gezählt über Einzelfilter-Treffer **und** SoD-Findings
zusammen — bewusst kein gewichteter Einzelwert, damit die Herleitung nachvollziehbar bleibt).
Darunter vier farbige Reiter (der aktive ist höher, wie im Management-Bereich):
**Benutzer** (Stammsatz: Name, Typ, Benutzergruppe, Status/Sperrgrund, letzter Login, Sleeping,
Gültigkeitszeitraum, Passwort-Daten; soweit die USR02-Felder im Graphen geladen sind),
**Rollen & Sammelrollen** (direkt zugewiesene Rollen mit Gültigkeit; bei Sammelrollen die enthaltenen
Einzelrollen, bei Einzelrollen die Sammelrolle, über die sie ebenfalls ankommen; umschaltbar zwischen **Liste** und **Graph**: User → Rollen/Sammelrollen → enthaltene Einzelrollen, Klick auf eine Rolle öffnet deren Details; der Graph ist animiert im Stil von Neo4j Bloom — Kraft-Layout, schwebende Knoten, per Ziehen verschiebbar — und hat ein **Vollbild**), **Einzelfilter** und
**SoD**. Die beiden letzten zeigen dieselbe Tabelle wie die Ergebnisansicht (User, Regel, Bezeichnung,
Kritikalität, Typ, Root-Cause) mit Kritikalitäts-Filter; ein Klick auf die Regel springt in die gefilterte
Ergebnisliste, der „Root-Cause"-Button zum passenden Query- bzw. Regel-Root-Cause. „Zurück" führt dorthin
zurück, woher Sie kamen (Ergebnisliste bzw. Root-Cause-Graph, ein aktives Vollbild wird zuvor sauber beendet).

*Initialkennwort:* `PWDINITIAL = 1` zeigt „ja". `2` ist ein Mischfall und erscheint als „vermutlich
(unsicher)" — jedoch nur, solange das Passwort nicht nachweislich geändert wurde; ist das Änderungsdatum
gesetzt und vom Vergabedatum verschieden, steht dort „nein" (gleiche Regel im Konsistenzcheck
„Initialpasswörter").

**Legende + eigene Farben.** Unter dem Graphen zeigt eine Legende alle vorkommenden Knotentypen
samt Rand-Modifiern (technisch/verwaist). Ein Klick auf einen Farbpunkt öffnet den nativen
Systemfarbwähler; die gewählte Farbe wirkt sofort auf alle offenen Graphen (Pfad/Radial/
Baum-Vollansicht) und bleibt browserlokal gespeichert (kein Server-Konfig, rein persönliche
Einstellung je Gerät/Browser).

**Quellenkennzeichnung.** Derselbe Akteur kann einen Treffer über **mehrere Quellen** erreichen —
das wird je Zeile als kurze Anmerkung kenntlich gemacht. Wertidentische Paare aus eigener Definition
und generiertem Profil werden dabei zu **einer** Zeile zusammengefasst (das Profil ist dann nur die
kompilierte Form der Definition); nur bei **abweichenden** Werten bleiben beide Zeilen stehen — das
ist der aussagekräftige Divergenzfall (→ D4). Mehrere Zeilen für dieselbe Rolle mit
**unterschiedlichen** Werten sind also kein Anzeige-Fehler, sondern echte, verschiedene
Berechtigungsinstanzen bzw. eine Design-≠-Generiert-Divergenz:

| Anmerkung | Bedeutung |
| --- | --- |
| **(eigene Definition)** | Die Rolle trägt die Berechtigung direkt selbst (`AGR_1251` → Role-`HAS_AUTH`) — erscheint nur, wenn es für denselben Akteur zusätzlich eine zweite Quelle gibt. |
| **(eigene Definition = generiertes Profil X)** | Eigene Definition **und** das generierte Profil X tragen für dieses Objekt **exakt dieselben** Werte — das Profil ist hier nur die kompilierte Form der Definition. Beide werden dann zu **einer** Zeile zusammengefasst (statt zweier wertidentischer Zeilen). |
| **(über generiertes Profil X)** | Kommt über das von der Rolle generierte Profil X (Role-`HAS_PROFILE`→Profile-`HAS_AUTH`) — das, was beim Benutzerabgleich tatsächlich in `UST04` geschrieben und zur Laufzeit geprüft wird. Erscheint eigenständig nur, wenn es von der eigenen Definition **abweicht** (sonst zusammengefasst, s. o.). |
| **(über enthaltene Rolle X)** | Die angezeigte Rolle ist eine **Sammelrolle**, die Rolle X als Einzelrolle bündelt (`CONTAINS`); X selbst trägt die Berechtigung. |

Fallen „eigene Definition" und „generiertes Profil" für **dasselbe** Berechtigungsobjekt
**auseinander**, erscheint zusätzlich ein roter Link, der direkt zur Detailansicht des
Konsistenzchecks **D4** („veraltete/nicht generierte Profile") springt — in zwei Ausprägungen:
**„weicht vom generierten Profil ab · D4"** (Profil existiert für dieses Objekt, hat aber
unterschiedliche Werte je Feld) und **„kein passendes generiertes Profil gefunden · D4"** (das
generierte Profil hat für dieses Objekt **gar keinen** Treffer — der schwerwiegendere Fall, ohne
Werteabgleich). Hintergrund: in SAP wird eine Rolle erst nach dem Generieren des Profils zur
Laufzeit wirksam — weicht die gepflegte Definition vom generierten Profil ab oder fehlt der
Profiltreffer ganz, zeigt die „eigene Definition"-Zeile etwas, das ggf. **nicht** (mehr) aktiv ist.
Diese Annahme (Rollendefinition ≈ generiertes Profil) ist keine Root-Cause-Eigenheit, sondern gilt
für die gesamte Can-Do-/SoD-Auswertung der App (`materialize_matches_*.cypher`); D4 ist der dafür
vorgesehene Konsistenzcheck. In den **Graph-Ansichten** steht dieselbe Prüfung (ohne klickbaren
Link, da der Hover-Tooltip nicht interaktiv ist) als zusätzliche rote Zeile im Kanten-Tooltip der
betroffenen Rolle.

**Folgeprofile.** PFCG legt bei großen Rollen mehrere generierte Profile an (Basisname plus
laufende Nummer, z. B. `T-F0100831`, `T-F01008319`), im Datenbestand hängt aber nur das erste an der
Rolle. Profile mit dem Basisnamen einer Rolle plus Ziffern (höchstens 12 Zeichen) gelten deshalb als
von dieser Rolle erzeugt: Sie werden als „über generiertes Profil" der Rolle gezeigt, erscheinen
nicht als „verwaist" und lösen den D4-Link nicht aus.

**Gruppierung + Werte-Filter.** Eine Rolle mit **mehreren Berechtigungsinstanzen** für dasselbe
Objekt (in SAP zulässig; die Instanzen dürfen **nicht** aggregiert werden, s. AE-03) erscheint
**einmal** als Kopf, ihre matchenden Instanzen darunter eingerückt — statt vieler Zeilen mit
gleichem Rollennamen. Ein zweiter Umschalter **„alle" / „nur Treffer"** (Default **„nur Treffer"**)
zeigt wahlweise alle Feldwerte (Treffer grün markiert) oder **nur** die zur Anforderung passenden
Werte (ohne Markierung) — hilfreich bei Rollen mit sehr vielen TCodes/Werten. Wirkt gleichermaßen in
der Tabelle wie in den **Graph-Ansichten** (Knoten-Label + Hover-Tooltip zeigen dieselbe Reduktion);
liefert die Reduktion für ein Feld keinen Treffer (z. B. weil der Treffer nur über ein anderes Feld
zustande kommt), fällt die Anzeige auf die vollen Werte zurück statt leer zu bleiben.

**Rollen-Detailseite.** Erreichbar per Klick auf einen Rollennamen (Tabelle) bzw. Rollen-Knoten (Graph), über
**Ergebnisse › Rollen-Detail** oder über das Feld **Rollen-Detail** in der linken Filterleiste (Suche nach
Rollen-ID oder Bezeichnung mit Vorschlägen); die linke Filter-/Läufe-Sidebar bleibt sichtbar. Oben stehen
**KPI-Kacheln** (zugewiesene User, Transaktionen, Berechtigungsobjekte, Einzelfilter-Funde, SoD-Funde), darunter
fünf farbige Reiter (der aktive ist höher, wie im Management-Bereich): **Rolle** (Stammdaten: Beschreibung,
Subtyp, Elternrolle, generiertes Profil + Generierungsstatus inkl. Profilstatus-Bedeutung, Ersteller/letzter
Änderer als „Name (Kürzel)" + Datum, Gültigkeit der Zuweisung des betrachteten Users, Anzahl zugewiesener User;
umschaltbar auf einen **Graphen**, s. u.), **Transaktionen** (effektiv aus `S_TCODE` + Rollenmenü),
**Berechtigungsobjekte** (mit den in der Rolle gepflegten **Feldwerten** je Instanz; eine **Instanz** ist eine
Berechtigung (AUTH) des Objekts in der Rolle — mehrere gibt es z. B. bei unterschiedlichen Org-Werten, sie werden
nicht zusammengefasst; Werte: Bereiche als `von..bis`, `*` unverändert, lange Listen gekappt mit Tooltip),
**Einzelfilter-Fund** (welche Einzelfilter die Rolle **allein** erfüllt) und **SoD-Fund** (welche Regeln die Rolle
**allein** auslösen kann — Intra-Rollen-Konflikt); die beiden letzten **rollenzentrisch** (frisch berechnet,
unabhängig vom Lauf), mit Kritikalitäts-Filter. Ersteller/Änderer **und** die Zuweisungs-Gültigkeit zeigen den
Usernamen, sofern der betreffende User (noch) im Dataset vorhanden ist — sonst nur das SAP-Kürzel (Basis-Team-Accounts
ohne Dialog-Zugang stehen z. B. nicht zwingend als eigener User im Extrakt). Die **Anzahl zugewiesener User** (Kachel)
ist anklickbar und öffnet eine eigene **Nutzerliste** (ID · Name · Benutzertyp · Benutzergruppe · Letzter Login ·
Sleeping) — dieselbe Listenseite wie beim Konsistenzcheck-Drilldown (s. u.). Hat eine Rolle selbst **keine
S_TCODE-Berechtigung** (Sammelrolle, abgeleitete Rolle oder reine Daten-/Org-Berechtigungsrolle), steht im Reiter
**Transaktionen** statt der Listen ein Erklärtext — die Leere entspricht dann dem Extrakt, es ist kein Importfehler.

**Rollen-Graph.** Im Reiter *Rolle* zeigt der Umschalter **Graph** das Umfeld der Rolle im Bloom-Stil (Kraft-Layout,
schwebende Knoten, Vollbild): Sammelrollen, die sie enthalten, enthaltene Einzelrollen, Ableitung (Eltern-/Kind-Rolle)
und zugewiesene User (begrenzt, der Rest als „+N weitere User"). Klick auf einen Knoten öffnet die Rollen- bzw.
User-Detailseite. Ein separates **Generierungsdatum** ist im SAP-Extrakt nicht enthalten und wird daher nicht gezeigt.

Die Matches-Tabelle zeigt dafür **User · Name · Query · Bezeichnung (Kurzbezeichnung der Query) ·
Kritikalität · Root-Cause** — Nutzertyp/Status sind hier bewusst weggelassen (stehen ggf. in der
Stammdaten-Kachel), stattdessen ist auf einen Blick erkennbar, **welche** Query mit **welcher
Kritikalität** gematcht wurde. Die Findings-Tabelle zeigt keine Sleeping-Spalte mehr (dafür den
Root-Cause-Button, s. o.). Die **Regel-Zelle** der Findings-Tabelle ist klickbar — filtert (analog
zur klickbaren User-Zelle sowie zur Regel-/Query-Spalte der Ergebnisse-Übersicht) dieselbe Ansicht
auf diese Regel, statt zur Root-Cause-Seite zu wechseln (die braucht immer einen konkreten User).

(konsistenzchecks)=
## 4 · Konsistenzchecks

Menü mit drei Punkten — alle wechseln im Hauptbereich (anstelle von Filter/Ergebnisse) auf den
Check-Katalog des jeweiligen Bereichs; „&larr; zurück zu Ergebnisse" wechselt zurück.

| Befehl | Wirkung |
| --- | --- |
| **User-spezifisch** | Check-Katalog Kategorien A/B/C/D/E (kritische Berechtigungen, Benutzerstamm-Hygiene, Zuweisungskonsistenz, Gültigkeit/Zeitbezug, referenzielle Integrität). |
| **Rollen-spezifisch** | Check-Katalog Kategorie R (Rollendesign/-qualität — Struktur/Generierung, Zuordnung/Reichweite, Risiko/SoD, Wartbarkeit). |
| **Import** | Check-Katalog Kategorie I — Import-Evidenz (I1): Vollständigkeitsnachweis gegen den Quell-SAP-Extrakt, je Quelltabelle Quellzeilen gegen das Graph-Ergebnis abgeglichen (Prüfungsnachweisführung). Dataset-weit, kein User-/Rollenbezug. |

**Rollen-Rankings (R19, R20) und anklickbare Rollen.** In der Box „Risiko & SoD“ des Rollen-
Katalogs stehen zwei Ranglisten: **R19** — Rollen mit den meisten **SoD-Findings** (Intra- und
Inter-Rollen-Konflikte zusammen; setzt die Evidenz des Laufs voraus) und **R20** — Rollen, die die
meisten **Einzelfilter-Queries allein erfüllen** (nur Queries mit Treffern im Lauf; Sammelrollen
zählen mit ihren Einzelrollen, Spalte „Typ“). Beide haben den Parameter **Top-N** (10/25/50/100) und
eine Spalte **Lauf**, die den ausgewerteten Lauf nennt; bei R19 ist das der jüngste Lauf mit
SoD-Evidenz, bei R20 der jüngste mit Einzelfilter-Treffern. In jeder Ergebnistabelle der
Rollen-Checks ist die **Rolle anklickbar** und öffnet die **Rollen-Detailseite** (Stammdaten,
TCodes, Berechtigungsobjekte mit Werten, Einzelberechtigungen, SoD-Regeln); „← zurück“ führt zur
Ergebnistabelle des Checks zurück. Das Dataset kommt aus dem Lauf der Zeile bzw. dem jüngsten Lauf
des gewählten Datasets. R20 braucht beim ersten Aufruf einige Sekunden (bei allen Queries des
Rulesets rund eine halbe Minute) und wird danach kurz zwischengespeichert.

**Import-Evidenz (I1) im Detail.** (Die ausführlichere Sicht — mit Kennzahlen, Dateihash, Stammdaten und Export —
steht im {ref}`Import-Protokoll <import-protokoll>` im Menü „Admin“.) Nutzt den bei jedem Import automatisch mitgeschriebenen
Rekonziliierungsdatensatz (kein separater Lauf nötig — sofern das Dataset seit Einführung dieses
Checks (Server-)importiert wurde, sonst erscheint ein Hinweis statt Zahlen). Je Quelltabelle:
Quellzeilen, ggf. gefilterte Zeilen (z. B. `DELETED='X'`), verworfene Sensibel-Spalten, das
resultierende Graph-Ergebnis (Knoten-/Kantenzahl) und ein Status — **OK** (echte 1:1-Erwartung
erfüllt), **Hinweis** (Tabelle bündelt/dedupliziert bewusst, z. B. Berechtigungs-Feldwerte nach
AE-03, oder ein Kantentyp wird von mehreren Quelltabellen gemeinsam genutzt), **Abweichung**
(echte 1:1-Erwartung nicht erfüllt) oder **nicht im Extrakt** (optionale Tabelle fehlte). Auf der
Check-Detailseite zusätzlich ein eigener **Report-Block** (PDF/CSV) mit der **vollständigen**
Tabelle-für-Tabelle-Rekonziliierung inkl. Deckblatt (Unternehmen/System/Anlass/Ersteller/Stichtag)
— der allgemeine „Bericht herunterladen" (s. u.) zeigt I1 nur als einen Katalogeintrag mit
Trefferzahl, für die lückenlose Prüfungsnachweisführung ist dieser dedizierte Report gedacht.

Adressiert die **Qualität und allgemeinen Risiken des geladenen Berechtigungskonzepts selbst** —
unabhängig von einer konkreten SoD-Regel. **Je Raster-Box eine eigene, umrahmte Tabelle** — im
User-Bereich gerastert nach Kategorie: Layout 2×2 (A·B / C·D) plus **E zentriert darunter** mit
**Kategorie-Pills A–E** (+ „alle") darüber; im Rollen-Bereich gerastert nach Thema (Struktur &
Generierung, Zuordnung & Reichweite, Risiko & SoD, Wartbarkeit & Design), ebenfalls 2×2 mit
Themen-Pills darüber — statt einer einzigen langen Tabelle. Je Zeile steht die **Prüfung fett
mit der Begründung darunter klein** — auch ohne Fachwissen verständlich, nicht nur der Kurztitel.
Die letzte Spalte **„Ergebnisse"** zeigt die zuletzt in dieser Session gesehene Trefferzahl je
Check, sonst **„noch nicht ausgeführt"**, solange keine Check-Logik existiert.

Klick auf eine Zeile **wechselt** (kein Pop-up/Dialog, derselbe Grundsatz wie beim Katalog
selbst) auf eine **eigene Ergebnis-Ansicht**: der Check-Titel links, **ID/Kategorie/Prio-Chips +
„← zurück zum Katalog"** rechtsbündig auf Höhe der Überschrift; darunter **zweispaltig wie die
Findings-Ansicht**. **Links:** Begründung (immer sichtbar, auch bei noch nicht implementierten
Checks), darunter — sobald die Check-Logik existiert — ein schmales Formular mit
**Dataset-Auswahl** und der Anzeige des **Stichtags** (= Downloaddatum der SAP-Extrakte, eine
Eigenschaft des Datasets, kein Lauf-Filter mehr — über „ändern…" global korrigierbar, wirkt dann
auf alle künftigen Läufe/Checks dieses Datasets) mit **„Ausführen"** (zeigt während der Anfrage
einen Spinner), darunter eine **Schnellauswahl „Weitere Checks · …"** mit allen Checks derselben
Box (Kategorie bzw. Thema, analog zur Läufe-Liste, funktioniert auch von einem noch nicht
implementierten Check aus) — Klick wechselt direkt zum nächsten Check, ohne zurück zum Katalog
zu müssen; die Dataset-Auswahl bleibt dabei erhalten, sodass sich eine ganze Box mit demselben
Dataset durchklicken lässt. **Rechts** das Ergebnis: einige Checks zeigen über der Tabelle eine
**Pill-Filterzeile** (z. B. Sperrgrund bei „Gesperrte User mit kritischen Rollen", Status
aktiv/gesperrt, Sleeping-Tage 90/180/360) — Klick auf einen Pill startet bei bereits sichtbarem
Ergebnis sofort einen neuen Lauf, ohne erneut „Ausführen" klicken zu müssen — daneben ein
**Tabelle/Graph-Pill**: für **A1–A3** (SAP_ALL/SAP_NEW/kritische Standardprofile) scharf — zeigt
den User→(Rolle→)Profil-Pfad als Graph (Cytoscape.js, User-Knoten blau, Profil-Knoten grün), für
alle anderen Checks weiterhin deaktiviert („kommt später", analog zu den SoD-Ergebnissen). Hat
der Check eine Zusammenfassung **und** eine Detailliste (z. B. „Wer hat SAP_ALL"), zeigt die
Tabellenansicht oben **Summary-Kacheln** (Werte menschenlesbar, z. B. „aktiv"/„gesperrt" statt
roher Spaltennamen), darunter die **Detailtabelle** (Spalten variieren je Check, Überschriften
ebenfalls menschenlesbar übersetzt statt der rohen Cypher-Spaltennamen) — **Spaltenköpfe sind
klickbar und sortieren die Tabelle** (numerisch oder alphabetisch je nach Inhalt), ein kleines
Dreieck (▲/▼) zeigt Spalte und Richtung; erneuter Klick dreht um. Bei manchen Checks (aktuell
A4) erscheint je Zeile zusätzlich ein **„Root-Cause"-Button**, der auf dieselbe **Root-Cause-Seite**
wechselt wie beim SoD-/Einzelfilter-Root-Cause (s. o.) und zeigt, welche konkrete(n) Rolle(n)/
Profil(e) mit welchen Berechtigungswerten den Treffer auslösen; deren „← zurück" führt wieder zu
diesem Konsistenzcheck-Ergebnis (nicht zum Katalog). Checks ohne Zusammenfassung zeigen nur die
Detailtabelle. Besteht die Summary aus **genau einer** Kachel und ist die Detailtabelle eine
Nutzerliste (z. B. „Aktive Dialog-User ohne Anmeldung" B1), ist die große Kennzahl **anklickbar**
und öffnet — frisch aus der Datenbank angereichert (ID · Name · Benutzertyp · Benutzergruppe ·
Letzter Login · Sleeping) — dieselbe Nutzerliste-Seite wie bei „Zugewiesene User" auf der
Rollen-Detailseite. „← zurück zum Katalog" (eigener Button am Check-Ergebnis selbst) wechselt zurück
zum Katalog. Noch nicht implementierte Checks zeigen rechts nur einen Hinweis statt eines Ergebnisses.

**Keine Persistenz (bewusst):** ein Check-Lauf erzeugt keinen `(:Run)`-Knoten und wird nirgends
gespeichert — das Ergebnis lebt nur im Browser für die Dauer der Session. Die zuletzt gesehene
**Trefferzahl** wird clientseitig zwischengespeichert und ersetzt danach in der Katalog-Tabelle
den Platzhalter „noch nicht ausgeführt" — das ist ein reiner UI-Cache, kein Server-Zustand, und
geht beim Neuladen der Seite verloren. Der vollständige Katalog mit
Begründung steht in
[`KONSISTENZCHECKS.md`](https://github.com/neoprehn/iam/blob/main/KONSISTENZCHECKS.md), der
technische Rahmen in [`ROADMAP-ARCHIV.md`](https://github.com/neoprehn/iam/blob/main/ROADMAP-ARCHIV.md),
Phase 7.

## 5 · Sichern

| Befehl | Wirkung |
| --- | --- |
| **Backup / Restore** | Öffnet den Dialog: **Backup erstellen** (Quelldaten-ZIP), Option **danach leeren** (Backup & Clear), und die **Backups-Liste** mit **↻ Wiederherstellen** und **↓ Herunterladen**. |

Backups enthalten nur die **bereinigten Quelldaten** — keine Findings (die werden nach dem
Wiederherstellen neu ausgewertet). Backups bleiben lokal.

Im selben Dialog, separat darunter: **Lauf-Backups** — sichert einen einzelnen
**Auswertungslauf** (Run + Findings, ohne Evidenz; die ist über „Evidenz" im Ribbon jederzeit
neu berechenbar) als eigenes ZIP. Jedes Dataset trägt dafür eine **Dataset-uid**, die beim
Wiederherstellen mit der im Lauf-Backup gespeicherten uid verglichen wird: weicht sie ab (das
Dataset wurde seither neu befüllt), fragt die App vor dem Restore ausdrücklich nach.

## 6 · Verwalten

| Befehl | Wirkung |
| --- | --- |
| **Bereinigen** | Dialog: **Dieses Dataset löschen** (nur das gewählte Dataset, nach Rückfrage) oder — abgesetzt im „Gefahrenbereich“ — **Alle Datasets löschen**, was **sämtliche** Datasets betrifft und eine Texteingabe („ALLES LÖSCHEN“) als Bestätigung verlangt (Ruleset & Schema bleiben in beiden Fällen erhalten), sowie separat **einen einzelnen Auswertungslauf löschen** (Run + Findings; Dataset und andere Läufe bleiben unberührt). |

Beide Aktionen fragen vor dem Ausführen nach.

## 7 · Admin

| Befehl | Wirkung |
| --- | --- |
| **Query Management** | Link direkt auf die eigene Seite `/admin.html` (kein Zwischendialog). |
| **Masterdata** | Link direkt auf die eigene Seite `/admin-masterdata.html` (kein Zwischendialog). |
| **Scope** | Link direkt auf die eigene Seite `/admin-scopes.html` (kein Zwischendialog). |
| **Dokumentation** | Öffnet die Dokumentation auf Read the Docs in einem neuen Tab — in der gerade eingestellten Sprache (Deutsch bzw. Englisch). |
| **Import-Protokoll** | Öffnet das **Import-Protokoll (Vollständigkeitsnachweis)** des gewählten Datasets (s. {ref}`Import-Protokoll <import-protokoll>`). |
| **Fehlerprotokoll** | Dialog mit fehlgeschlagenen Jobs (Import/Lauf/Backup/Restore/Bereinigen) — **persistent**, überlebt einen Container-Neustart (Datei `data/logs/job_errors.jsonl`). Neueste zuerst. |

### Query Management (eigene Seite, eigene Ribbon-Bar)

Erreichbar &uuml;ber das Men&uuml; „Admin" (Gruppe „7 &middot; Admin") &rarr; „Query Management".
Eigene Ribbon-Gruppen: **Anzeige**
(Aktualisieren), **Bearbeiten** (Aendern/Speichern/Abbrechen; Speichern/Abbrechen aktiv sobald etwas ge&auml;ndert wurde),
**PFCG-Vorschlag** (nur im Modus Einzelfilter, s. u.), **Backup** (Overlay-Datei des gew&auml;hlten
Rulesets herunterladen) und **Zur&uuml;ck** (zur Auswertung).

Das fr&uuml;her eingebettete Masterdata-Panel ist aus Query Management entfernt; die Pflege der
Kataloge erfolgt zentral auf der eigenen Seite **Masterdata** (`/admin-masterdata.html`).

Links: **Filterset** w&auml;hlen (aktuell 3 Rulesets), darunter der **Modus-Umschalter
„Einzelfilter"/„SoD"** — wechselt Liste, Filter und Detailbereich, ohne die Auswahl im jeweils
anderen Modus zu verwerfen. Darunter **Suche** (unterst&uuml;tzt `*` als Platzhalter, z. B.
„BC-SEC*", wirkt in beiden Modi) und je Modus eigene Filter: **Einzelfilter** nach
**Modul/Kritikalit&auml;t/Query-Typ**, **SoD** nur nach **Kritikalit&auml;t**. Die Liste zeigt
ID + Bezeichnung, eigene/abgeleitete bzw. bearbeitete Eintr&auml;ge markiert.

**Modus Einzelfilter** — rechts nach Auswahl einer Query: oben dauerhaft sichtbar die
**Stammdaten** (Kurz-/Langbezeichnung, Kritikalit&auml;t, Modul, Query-Typ, „TCode ignorieren" —
die **Kurzbezeichnung** ist es, was in den Sidebar-Filtern der Auswertung als Name erscheint),
darunter drei **Tabs**:

- **Aufbau** — Transaktionen und Berechtigungsobjekte der Query. Im Bearbeiten-Modus als
  **Texteditor** editierbar (ein Eintrag je Zeile — Transaktionen: ein TCode je Zeile;
  Berechtigungsobjekte: `Objekt | Feld | UND/ODER | Wert1,Wert2`), analog zum Klausel-Texteditor
  bei SoD-Regeln. Seltene `audit`/`stad`-Sonderflags unver&auml;ndert gebliebener Zeilen bleiben
  beim Speichern erhalten, auch wenn die Zeile selbst nicht angefasst wurde.

  **Werte schreiben — Sternchen, Muster, Bereiche.** Die Schreibweise gilt für alle Felder (und für Transaktionen):

  | Schreibweise | Bedeutung | Beispiel |
  | --- | --- | --- |
  | `*` | **beliebiger Wert** — die Berechtigung muss das Feld nur belegen, egal womit (auch mit einem echten `*`) | `OBJNAME = *`: „irgendein Programm“ |
  | `$` oder `$*` | **echtes Sternchen** — die Berechtigung muss selbst `*` tragen (uneingeschränkt). `$` ist die alte Schreibweise der mitgelieferten Filter | `DICBERCLS = $`: „Tabellenpflege uneingeschränkt“ |
  | `$$` | ein echtes `$` | |
  | `$BUKRS` u. ä. | bleibt **wörtlich** (Org-Platzhalter) | |
  | `SE3*` | **Präfix-Muster:** `SE3` plus **mindestens ein** weiteres Zeichen — trifft `SE37`, `SE38`; nicht `SE3`, nicht `SE48` | TCode `SE3*` |
  | `SE34..SE39` | **Bereich** in der **Berechtigung** (Rolle): alle Werte dazwischen, zeichenweise verglichen. Im **Filter** sind Bereiche nicht vorgesehen — dort einzelne Werte oder Präfix-Muster schreiben | Rolle mit `SE34..SE39` findet einen Filter auf `SE37` |

  Präfix-Muster wirken **in beide Richtungen:** Hat eine Rolle `SE3*`, finden Filter auf `SE37` oder `SE38` diese Rolle; hat der Filter
  `SE3*`, trifft jeder passende Wert der Rolle. Bei **Transaktionen** bedeutet ein einzelnes `*`: keine TCode-Prüfung. **Org-Felder:**
  Zusätzlich wirkt die Org-Variante des Laufs; „Übergreifend“ verlangt dort immer ein echtes `*`, unabhängig von der Schreibweise im Filter.
  **UND/ODER** gilt je Zeile: bei ODER genügt ein Wert, bei UND müssen alle Werte vorhanden sein.

  **Assistent** (Button im Bearbeiten-Modus, über den beiden Editoren) — geführte Auswahl der
  Berechtigungsobjekte und -werte zu **einem** TCode, statt alles als Text zu tippen. Enthält die
  Query mehrere TCodes, erscheint vorab eine Auswahl; bei genau einem öffnet sich direkt derselbe
  Dialog wie bei „Aus TCode ableiten" (Dataset wählen, SU24-Vorschlag und reale Werte als Chips).
  Er ist auf die **aktuelle Query vorbelegt** (auch auf ungespeicherte Änderungen im Editor):
  Objekte, die die Query schon enthält, sind angehakt und zeigen ihre aktuellen Werte, weitere laut
  SU24 geprüfte Objekte sind **nicht** angehakt und lassen sich zum Hinzufügen anhaken. „Übernehmen"
  schreibt das Ergebnis **nur in den Texteditor zurück** — gespeichert wird danach wie gewohnt über
  „Speichern" oder „Speichern unter…". Dabei gilt: ein **abgehaktes** Objekt entfällt mit allen
  seinen Zeilen; Objekte, die der TCode nicht kennt (selbst ergänzte), und Felder außerhalb der
  SU24-Vorschläge eines angehakten Objekts bleiben **unangetastet**; geänderte Zeilen behalten ihre
  Position. Im Dialog zeigt ein **Dropdown** die TCodes der Query; ein Wechsel lädt den Vorschlag
  neu (noch nicht übernommene Änderungen im Dialog gehen dabei verloren) — so lässt sich schnell
  umschalten, falls man sich anders entscheidet. „Übernehmen" schließt den Dialog; für einen
  weiteren TCode startet man den Assistenten einfach erneut.
- **Risiko** — Risikoart/-stufe/-status (Dropdowns), Freitext zum potenziellen Risiko dieser
  Berechtigung, **Threat-Walkthrough** (Schritt-für-Schritt-Angriffspfad für die Threat-Analyse)
  sowie **Quellen** (Internetquellen/Referenzen, eine URL je Zeile).
- **Controls** — Freitext: mitigierende Ma&szlig;nahmen.

**Speichern unter&hellip;** (Button neben „Speichern", nur im Bearbeiten-Modus) legt eine
komplett **unabh&auml;ngige Kopie** der aktuell ge&ouml;ffneten Query unter einer neuen ID an —
&uuml;bernimmt dabei den **aktuellen Formularzustand inkl. noch ungespeicherter &Auml;nderungen**
(auch am Aufbau). Vor dem Anlegen erscheint eine Warnung, dass die Kopie unabh&auml;ngig wird und
sp&auml;tere &Auml;nderungen an einer der beiden Queries sich nicht auf die andere auswirken.

**PFCG-Vorschlag** (Ribbon-Button „Aus TCode ableiten", nur Modus Einzelfilter) — baut eine
komplett **neue** Query, statt eine bestehende zu kopieren: Dataset und Transaktion (TCode)
w&auml;hlen, „Vorschlag laden" zeigt je vom TCode gepr&uuml;ftem Berechtigungsobjekt die Felder mit
**SU24-Vorschlag** (aus USOBT_C) **und** den **real h&auml;ufigsten beobachteten Werten** aus den
bereits importierten Rollen dieses Datasets (mit Trefferanteil, z. B. „01 (32&nbsp;%)") — Klick auf
einen realen Wert-Chip &uuml;bernimmt ihn ins Wertefeld der Zeile. Org-Felder sind mit einem
**„Org"**-Badge markiert und standardm&auml;&szlig;ig auf `*` vorbelegt (die eigentliche
Org-Einschr&auml;nkung l&auml;uft &uuml;ber Org-Profile, nicht &uuml;ber die Query selbst). Je
Objekt abw&auml;hlbar (Checkbox), je Feld **UND**/ODER f&uuml;r mehrere Werte umschaltbar. Neue
Query-ID + Bezeichnung vergeben, „Speichern &amp; &uuml;bernehmen" legt die Query im selben Overlay
(`queries.custom.json`) an wie „Ableiten" — Felder ohne Wert werden nicht &uuml;bernommen.

**Modus SoD** — rechts nach Auswahl einer Regel: Stammdaten (Kurz-/Langbezeichnung,
Kritikalit&auml;t, Reason-Code), darunter drei **Tabs**:

- **Aufbau** — die CNF-Klausel-Struktur: je Klausel die enthaltenen Queries (ID + Bezeichnung);
  alle Klauseln zusammen sind UND-verkn&uuml;pft, innerhalb einer Klausel reicht eine gematchte
  Query. Hat ein Ruleset noch keine `clauses` hinterlegt (aktuell CSI/CSI_BI, s. ROADMAP), zeigt
  der Tab ersatzweise den rohen Ausdruck (`expression`) und die Variablen-Zuordnung.
- **Risiko** / **Controls** — wie beim Einzelfilter, eigene Freitext-Felder je SoD-Regel.

**Speichern unter&hellip;** (wie beim Einzelfilter, s. o.) legt eine neue, unabh&auml;ngige SoD-Regel
unter einer neuen ID an — &uuml;bernimmt Stammdaten, Risiko und die aktuell im Formular stehenden
Klauseln (auch noch ungespeicherte &Auml;nderungen). Speichern/Abbrechen (Ribbon **oder**
Detailbereich) sowie „Overlay sichern" (Ribbon **Backup**) wirken im jeweils aktiven Modus auf den
passenden Overlay (`queries.custom.json` bzw. `sod_rules.custom.json`).

**One-Pager (PDF)** (Ribbon-Gruppe „Export", in beiden Modi) — exportiert die links ausgew&auml;hlte
Query bzw. SoD-Regel als einseitiges PDF (Hochformat A4) mit allen vorhandenen Informationen:
Stammdaten, Kritikalit&auml;ts-Badge (Farbe wie im Frontend), Risiko (Art/Stufe/Status,
Risikobeschreibung, Threat-Walkthrough, Quellen), Controls sowie den Aufbau — bei einer Query die
Transaktion(en) und die Berechtigungsobjekte-Tabelle, bei einer SoD-Regel die aufgel&ouml;ste
Klausel-Struktur (bzw. Ausdruck + Variablen-Zuordnung, falls keine `clauses` hinterlegt sind) samt
Kurzbezeichnung der referenzierten Queries. Leere Abschnitte (z. B. kein Risiko erfasst) werden
ausgelassen statt leer angezeigt. Layout ist auf ein Blatt ausgelegt und passt das bei den
&uuml;blichen Datenmengen auch zuverl&auml;ssig; ungew&ouml;hnlich viele Berechtigungszeilen laufen
auf eine zweite Seite &uuml;ber, statt Inhalt abzuschneiden.

&Auml;nderungen schreiben **nie** in die Vendor-Datei (`queries.json`), sondern in ein separates
Overlay (`queries.custom.json`) je Ruleset — Vendor-Updates &uuml;berschreiben eigene Anpassungen
dadurch nicht. Speichern/Ableiten wirkt **sofort** (kein extra Reload-Schritt n&ouml;tig).

### Masterdata (eigene Seite, eigene Ribbon-Bar)

Erreichbar &uuml;ber das Men&uuml; „Admin" (Gruppe „7 &middot; Admin") &rarr; „Masterdata".

Die Seite b&uuml;ndelt die Pflege der zentralen Kataloge:

- **Kritikalit&auml;ten** (ID intern berechnet; Label/Rang/Farbe/KRI editierbar)
- **Reason-Codes (SoD)**
- **Module** (ID technisch, aus Label abgeleitet)
- **Querytypen** (ID technisch, aus Label abgeleitet, mit Beschreibung)
- **Firmenlogo und Name im Produktnamen** — das Logo ersetzt das Standard-Badge im Header. Das Feld
  **„Name im Produktnamen“** setzt das erste Wort der Auflösung von KARMA („… Access Risk &amp; Monitoring
  Assistant“) in Kopf- und Fußzeile; leer bleibt der Standard „Key“. Beides wird nur **lokal** in
  `config/branding.json` gespeichert und nie ins Repository übernommen.

Diese Kataloge werden im Query Management als **Dropdowns statt Freitext** genutzt
(Kritikalit&auml;t/Datenschutz/RiskLevel sowie Modul/Querytyp/Reason-Code).

Der Abschnitt „Kritikalit&auml;t prominent an Einzelfilter/SoD" beschreibt die UI-Nutzung der
Katalogwerte (Badges/Farben/Filter) und ist **kein separater Stammdaten-Katalog**.

### Scope (eigene Seite, eigene Ribbon-Bar)

Erreichbar über das Menü „Admin" (Gruppe „7 · Admin") → „Scope". Verwaltet **persistente,
benannte Scope-Profile** — dieselbe Katalog-Auswahl (Einzelfilter/SoD-Regeln, filterbar nach
Namensmuster **der Bezeichnung** /Modul/Kritikalität/Query-Typ, Mehrfachauswahl per Checkbox) wie
im Assistenten-Schritt „Scoping", aber **dauerhaft gespeichert** und über beliebig viele Läufe/
Datasets desselben Rulesets hinweg wiederverwendbar (siehe „Gespeicherter Scope" oben).

Links: **Ruleset** wählen, darunter die Liste der für dieses Ruleset gespeicherten Scopes (mit
Zählung „N Einzelfilter, M SoD-Regel(n)"), „+ Neuer Scope". Rechts ein frei klickbarer
Mini-Stepper **① Einzelfilter · ② SoD-Regeln · ③ Speichern**:

- **① Einzelfilter** — Katalog-Tabelle (ca. 20 Zeilen sichtbar, Rest scrollt), Filter Namensmuster
  (matcht die Bezeichnung)/Modul/Query-Typ/Kritikalität, „alle (gefiltert) wählen"/„Auswahl
  leeren". Optional — auch ganz ohne Auswahl weiter zu ②.
- **② SoD-Regeln** — dieselbe Tabellenlogik für SoD-Regeln, zusätzlich ein Umschalter **„alle" /
  „nur mögliche"**: „nur mögliche" zeigt nur Regeln, deren sämtliche Klauseln durch die unter ①
  gewählten Einzelfilter abgedeckt sind (bidirektionale Verknüpfung über die CNF-Klausel-Struktur
  des Rulesets — aktuell nur beim SAP-R/3-Ruleset vorhanden; ohne diese Struktur erscheint ein Hinweis
  statt des Umschalters, alle Regeln bleiben sichtbar).
- **③ Speichern** — Name (nur bei Neuanlage änderbar), Beschreibung, **Nutzertyp-Profil** und
  **Sleeping (Tage)** (dieselben Achsen wie im „Neuer Lauf"-Formular), Zusammenfassung. Wählt man
  eine SoD-Regel, deren Klausel-Queries nicht schon unter ① angehakt sind, ergänzt die App diese
  beim Speichern **automatisch** (nie löschend) — die Zusammenfassung weist das aus („davon N
  automatisch ergänzt"), damit die Regel später auch tatsächlich auswertbar ist. Speichern
  erfordert mindestens einen Einzelfilter **oder** eine SoD-Regel.

Ein **neuer** Scope startet geführt bei ①; ein **bestehender** Scope öffnet sich direkt bei ③
(Zusammenfassung) — über den Stepper jederzeit zurück zu ①/② zum Nachjustieren, danach erneut
speichern oder löschen.

Scope-Profile beziehen sich auf Query-/SoD-Regel-**IDs** eines Rulesets — reines
Katalog-Vokabular, keine Mandantendaten — und liegen daher wie die Einzelfilter-/SoD-Regel-
Overlays im Ruleset-Ordner (`rules/<Ruleset>/scope_profiles.custom.json`), git-getrackt.

**Geplant** in diesem Bereich:

- **Stammdaten-Blatt: Query &rarr; System-Typ** (SAP R/3, S/4HANA, k&uuml;nftig weitere).
- **Neues Filterset importieren** — weitere Systeme als eigenes Ruleset, perspektivisch
  **SAP S/4HANA, Azure AD / Entra, Microsoft Dynamics, Salesforce** (das Datenmodell bleibt gleich).

> Die App hat **bewusst kein eigenes Benutzer-/Berechtigungskonzept**: sie läuft lokal bzw. wird als
> Container verteilt; der Zugriff wird über die Umgebung abgesichert.

## SAP Security: Angriffspfade (Prototyp)

Ribbon **8 · Security → Angriffspfade**. Idee wie bei BloodHound: Konten sind Knoten, „kann X“ sind Kanten,
gesucht sind kürzeste Wege zu **Tier-Zero-Konten** (SAP_ALL/SAP_NEW direkt oder über Rolle, dazu konfigurierbare
Rollenmuster/Konten). Die Kanten werden **statisch aus den Berechtigungswerten** abgeleitet — Ergebnis sind
*potenzielle* Pfade für Audit und Security, keine bewiesenen Exploits; es wird nichts ausgeführt.

| Art | Berechtigung | Bedeutung |
|---|---|---|
| lateral | `S_USER_GRP` ACTVT 02 (CLASS-Muster) | Kennwort/Stammdaten von Konten dieser Benutzergruppe ändern |
| lateral | `S_BTCH_NAM` (BTCUNAME-Muster) | Hintergrundjob unter dem Namen des Ziel-Kontos einplanen |
| direkt | `S_DEVELOP` 02 + DEBUG | Debug/Replace |
| direkt | `S_TABU_NAM`/`S_TABU_DIS` Änderung | Berechtigungs-/Benutzertabellen ändern |
| direkt | `S_LOG_COM` COMMAND `*` | beliebige OS-Kommandos |
| direkt | `S_USER_AGR` 02 auf eigene Rolle; 02 + 22 mit `S_USER_GRP` | sich selbst Rechte geben |
| direkt | `S_RFC` ACTVT 16 auf kritische Bausteine | Fernaufruf kritischer Funktionsbausteine |
| Remote-Markierung | `S_RFC` ACTVT 16 auf `*` bzw. kritische Funktionsgruppen/-bausteine | der Schritt ist aus der Ferne möglich (RFC) |

Ausgewertet wird zum **Stichtag des Datensatzes**; gesperrte, abgelaufene und Referenz-Konten zählen nicht. Die Ansicht zeigt
KPI-Kacheln (Konten mit Weg, direkt/lateral, remote-fähig), Filter, eine Tabelle mit Pfad-Graph je Konto und **Engpässe**
(Rollen/Profile, über die die meisten Konten ihre erste Eskalationsfähigkeit erhalten, und Zwischen-Konten). Der Katalog
(Objekte, Aktivitäten, kritische RFC-Bausteine, Tabellenliste, Tier-Zero-Definition) steht in
`config/security_catalog.json` und ist ein **Beispielkatalog**, der vor dem produktiven Einsatz fachlich zu prüfen und zu erweitern ist.
Grenzen: statische Sicht (Sperren/Gültigkeit werden berücksichtigt, Laufzeitprüfungen nicht), ein System je Datenbestand,
RFC-Vertrauensstellungen (SM59/RFCDES) sind noch nicht in der Extraktion.
