# Abwehr und Erkennung autonomer KI-Angriffe

!!! note "Übersetzung"
    Diese Seite ist eine deutsche Übersetzung von `docs/defense-en.md` (Commit-Stand `3194fee2bb98165eae369ddde52b4d59cc13731a`, 2026-10-14) aus dem Repository neo-artex, einem Fork von [jiwoochris/artex-global](https://github.com/jiwoochris/artex-global). Maßgeblich ist das englische Original. Befehle, Code, Regeln, Dateinamen, Log-Ausgaben und Indikatoren sind im Original belassen.

> Dieses Dokument hilft **Verteidigern**, zu verstehen, wie ein **autonomer KI-Penetrationstest-Agent** wie ARTEX arbeitet, damit Sie die Fähigkeit aufbauen können, solche Angriffe zu **erkennen und zu blockieren**. Es ist keine Anleitung zur Durchführung von Angriffen. Nutzen Sie alles hier Beschriebene nur, um Systeme zu schützen, die Ihnen gehören oder für die Sie eine ausdrückliche schriftliche Genehmigung zum Testen haben. Das Ausspähen oder Angreifen fremder Informations- und Kommunikationsnetze ohne Genehmigung ist selbst eine Straftat (siehe den [Sicherheits- und Missbrauchshinweis in der obersten README](https://github.com/jiwoochris/artex-global/blob/main/README.md)).
>
> Koreanische Fassung: **[자율 AI 공격 방어·탐지 가이드 (defense-ko.md)](https://github.com/jiwoochris/artex-global/blob/main/docs/defense-ko.md)**.

Ein autonomes KI-Angriffswerkzeug macht aus einem Penetrationstest, der früher ein manueller Vorgang war und von einem einzelnen Bediener von Hand durchgeführt wurde, einen rund um die Uhr laufenden automatisierten Vorgang, in dem ein LLM-Agent **Ziele selbstständig zerlegt, echte Werkzeuge ausführt und Entdeckungen ansammelt**. Der Gegner, dem sich ein Verteidiger gegenübersieht, wandelt sich vom „einen versierten Angreifer“ zu „einem Schwarm von Agenten, die nie ermüden und nie ruhen“. Dieser Leitfaden legt dar, was dieser Wandel von Erkennung und Reaktion verlangt.

---

## 1. Wie sich ein autonomer KI-Angriff von einem klassischen Scanner unterscheidet

Ein klassischer Schwachstellenscanner (zum Beispiel ein Werkzeug mit festen Signaturen) feuert eine vordefinierte Checkliste der Reihe nach ab und hört dann auf. Ein autonomer Agent wie ARTEX ist anders aufgebaut. Wie in der [Systemarchitektur](https://github.com/jiwoochris/artex-global/blob/main/README.md#system-architecture) beschrieben, wirken die folgenden Elemente zusammen und **führen mehrstufige Angriffsketten ohne menschliches Eingreifen zu Ende**:

- **Rollengetrennte Multi-Agenten.** Die Arbeit ist aufgeteilt auf `goals` (zerlegt Ziele), einen `planner` (der einzige Erzeuger von Intents, der die nächste Richtung bestimmt), mehrere `worker` (von denen jeder einen Intent mit echten Werkzeugen ausführt) und einen `mainagent` (der Punkt, an dem der Mensch eingebunden ist). Der Planner ist der einzige Intent-Erzeuger, und die Worker führen diese Intents parallel aus.
- **In einem Doppelgraphen angesammelter Zustand.** „Was existiert“ (der Asset-Graph) und „wie weit es getestet wurde“ (der Explorationsgraph) werden getrennt aufgebaut und über Anker verbunden. Dadurch **vertieft sich der Angriff schrittweise**, besucht dasselbe Asset aus neuen Blickwinkeln erneut und baut jeden nächsten Schritt auf früheren Beobachtungen auf.
- **Eine ereignisgesteuerte geschlossene Schleife.** Jedes Mal, wenn sich der Graph ändert, wacht der Planner auf und weist den nächsten Intent zu; die Schreibzugriffe der Worker lösen wiederum die nächste Runde aus. Dieser Kreislauf hört nicht auf, bis ein Ziel bewiesen ist.
- **Stabiles Fortschreiten serieller Angriffsketten.** Der Planner hält die Abhängigkeitsreihenfolge – „Injection-Punkt finden → Zugangsdaten erlangen → seitlich bewegen → Rechte ausweiten“ – einmal in einer gemeinsamen Todoliste fest und weist erst dann einen Intent für den nächsten Schritt zu, wenn dessen Vorgänger erfüllt ist. So läuft die Angriffskette auch in einer zustandslosen Sitzungsumgebung ohne Entgleisen bis zum Ende.
- **Das LLM variiert Payloads je nach Kontext.** Weil die ausgeführten Werkzeuge und Payloads keine festen Konstanten im Code sind, sondern Werte, die das LLM durch Lesen der Lage erzeugt, unterscheidet sich die Form jeder einzelnen Anfrage geringfügig.

### Warum das schwerer zu erkennen ist

- **Feste Signaturen passen schlecht.** Weil sich Payloads mit dem Kontext ändern, lassen sich Regeln, die eine bekannte bösartige Zeichenkette exakt abgleichen (WAF-Signaturen), leicht umgehen.
- **Er kann langsam und in menschenähnlichen Schüben vorgehen.** Der Agent ruht zwischen den Runden und ändert seine Richtung anhand von Ergebnissen, sodass eine Erkennung, die sich rein auf die Rate stützt („viele Anfragen in einem kurzen Zeitfenster“), ihn übersehen kann.
- **Aufklärung und Eindringen laufen als ein Fluss.** Die Lücke, in der ein Mensch Aufklärungsergebnisse prüft und Tage später manuell angreift, entfällt, sodass die Zeit vom ersten Kontakt bis zum Datenabfluss dramatisch schrumpft.

### Warum er sich trotzdem erkennen lässt – Verhalten lässt sich schwer verbergen

Statische Fingerabdrücke (der User-Agent, eine bestimmte Payload-Zeichenkette) kann der Betreiber nach Belieben ändern. Aber das **Verhaltensmuster eines autonomen Agenten** ist der Kern des Angriffs und lässt sich schwer ändern. Die Abschnitte 2 bis 4 unten gewichten diese verhaltensbasierte Sicht.

- Eine einzelne Quelle (oder eine kleine Menge rotierender Quellen) **verkettet Anfragen mehrerer unterschiedlicher Art** (Aufklärung → Enumeration → Authentifizierungsversuche → Ausnutzung) **innerhalb einer zusammenhängenden Sitzung**.
- Eine Erkundung, die **ohne Pause weiterläuft**, auch in Stunden, in denen ein Mensch vor Müdigkeit aufhören würde.
- Ein adaptives, nicht zufälliges Vorgehen, das **die nächste Anfrage systematisch mutiert** und dabei Hinweise aus fehlgeschlagenen Antworten nutzt.

---

## 2. Fingerabdrücke, die ein Verteidiger beobachten kann (IoCs und Signaturen)

Teilen Sie die Fingerabdrücke in zwei Sichten. **(a) Die Sicht des Ziels (Opfers)** – was Sie im ARTEX-Verkehr sehen können, der auf Ihr System gerichtet ist. **(b) Die Sicht des Betreibers bzw. der Forensik** – was Sie auf einem Host sehen können, auf dem ARTEX tatsächlich lief (oder auf einem kompromittierten Relay). Wichtig ist, beides nicht zu vermischen. Die von der Zielseite aus sichtbaren statischen Fingerabdrücke sind begrenzt; die Verhaltensfingerabdrücke sind der Kern.

### (a) Sicht des Ziels – Verkehr, der auf Ihr System gerichtet ist

- **Der User-Agent der Enrichment-Abfrage `artex-enrich/1.0`.** Wenn ARTEX ein Asset automatisch anreichert (DNS- und HTTP-Prüfungen), sendet es mit diesem User-Agent ein direktes `GET` an das Ziel (`enrich/enrich.go`). Dieser Pfad wird von ARTEX selbst erzeugt, unabhängig vom LLM, und ist dadurch gekennzeichnet, dass er **Weiterleitungen nicht folgt, Keep-Alive deaktiviert und nur den Anfang der Antwort liest, um den `<title>` zu extrahieren**. Die Standard-Parallelität beträgt 4. Wenn also Abfragen mit dem UA `artex-enrich/1.0`, die **eine kurzlebige Verbindung öffnen, ein einzelnes GET absetzen, nur den Titel lesen und die Verbindung trennen**, bei mehreren Assets gleichzeitig eintreffen, deuten sie stark auf Enrichment-Verkehr der ARTEX-Familie hin. Der Betreiber kann den UA jedoch ändern, **sein Fehlen bedeutet also keine Sicherheit**.
- **Der eigentliche Angriffsverkehr folgt dem Standard-Fingerabdruck des Werkzeugs.** Der Worker sendet Anfragen über die echten Werkzeuge, die er ausführt (externe Werkzeuge, die über Bash ausgeführt werden, sowie HTTP). Um diesen Verkehr über seinen eigenen Aufzeichnungs-Proxy zu leiten, schreibt ARTEX `HTTP_PROXY` und den Proxy-CA-Pfad in die Umgebungsvariablen des Unterprozesses – es **erzwingt aber keinen ARTEX-spezifischen User-Agent für den Angriffsverkehr**. Der User-Agent und die Header, die das Ziel sieht, sind also **die Standardwerte des Werkzeugs, das gerade lief** (der Standard-UA der verschiedenen Kommandozeilenwerkzeuge). Hat der Betreiber ihn nicht angepasst, bleibt ein gängiger Fingerabdruck von Automatisierungswerkzeugen bestehen; hat er ihn angepasst, kann der Verkehr so getarnt sein, dass er wie ein normaler Browser aussieht. Daher gilt: **Verlassen Sie sich nicht auf den Abgleich eines einzelnen UA, sondern kombinieren Sie ihn mit verhaltensbasierter Erkennung**.
- **Das eingebaute WebFetch-Werkzeug des Workers hinterlässt den User-Agent `norma/0.4`.** Anders als die externen Werkzeuge, die der Worker über Bash ausführt (oben), tragen die HTTP-Abfragen, die ARTEX direkt über das norma-SDK (`github.com/Autumn-27/norma`) ausführt – dessen WebFetch-Werkzeug –, in der Angriffsphase den Standard-User-Agent `norma/0.4` dieses SDK. Er ist auf der Leitung beobachtbar, wo der Verkehr als Klartext-HTTP läuft (oder an einem TLS-terminierenden Punkt geprüft wird), und eine [Suricata-Regel (sid 1000003)](https://github.com/jiwoochris/artex-global/tree/main/detections/suricata) gleicht dieses Präfix (`norma/`) ab. Dieser UA ist jedoch **nicht einzigartig für ARTEX** – andere auf dem norma-SDK aufbauende Werkzeuge teilen ihn –, sodass er wie `artex-enrich/1.0` ein stützender Hinweis und kein Beweis ist; und weil über Bash ausgeführte Werkzeuge ihre eigenen UAs verwenden, **bedeutet sein Fehlen keine Sicherheit**.
- **Es gibt keine eingebaute Ratenbegrenzung.** ARTEX selbst begrenzt den Zielverkehr nicht, und die Anfragerate bestimmen die externen Werkzeuge, die das LLM steuert. Stattdessen laufen standardmäßig 3 Worker je Aufgabe parallel, sodass **mehrere Intents gleichzeitig gegen ein Ziel laufen können**. Der Angriff kann daher als „langsame Einzelsitzung“ oder als „mehrere gleichzeitig laufende Blickwinkel“ erscheinen, weshalb er mit einem einzigen festen Schwellenwert schwer zu fangen ist.
- **Verhaltenssignaturen (am wichtigsten).** Das **gemeinsame Auftreten** der folgenden Muster weist auf einen autonomen Agenten hin:
  - Von einer Quelle (oder einer kleinen Menge rotierender Quellen) **verketten sich Aufklärung → Verzeichnis-/Endpunkt-Enumeration → Parameter-Probing → Authentifizierungs-/Injection-Versuche in kurzen Abständen**.
  - Aufeinanderfolgende Anfragen an denselben Endpunkt, die **systematisch auf Statuscode und Länge** der Antwort hin mutieren (adaptiv, kein zufälliges Fuzzing).
  - Eine Sitzung, die **über lange Zeit ohne Pause weiterläuft**, außerhalb üblicher menschlicher Arbeitszeiten.
  - Beharrlichkeit, die auch nach Fehlschlägen (401/403/429) weiter **Umgehungsvarianten** versucht, statt aufzugeben.

### (b) Sicht des Betreibers bzw. der Forensik – ein Host, auf dem ARTEX lief

Nutzen Sie diese Punkte, wenn Sie bei einer Einbruchsuntersuchung nach Spuren von ARTEX suchen, das auf einem Relay- bzw. Transit-Host installiert und ausgeführt wurde.

- **Standard-Listening-Port `:8787`.** Dies ist die Standard-HTTP-Listening-Adresse des ARTEX-Servers (`cmd/artex/main.go`, änderbar mit `--addr`). Wenn ein interner Host auf diesem Port die Verwaltungsoberfläche (Dashboard, Aufgaben, Asset-Graph) bereitstellt, ist das ein Grund, eine ARTEX-Instanz zu vermuten.
- **Der aufzeichnende MITM-Proxy `127.0.0.1:8788`.** Dies ist die Standardadresse des lokalen Proxys, der jede Bash-/HTTP-Ausführung der Worker durchgängig abfängt und aufzeichnet (der Standardwert von `--proxy` in `cmd/artex/main.go`, nur Loopback). Weil er seine eigene CA erzeugt, um TLS zu entschlüsseln und aufzuzeichnen (`mitmproxy-ca-cert.pem`), helfen zwei Hinweise: ob der Host **ein von ARTEX installiertes vertrauenswürdiges CA-Zertifikat** trägt und ob es Spuren davon gibt, dass die Umgebungsvariablen `HTTP_PROXY` und der Proxy-CA-Pfad in Unterprozesse geschrieben wurden. Diese Einspeisung geschieht in jedes Worker-Werkzeug, das ARTEX startet, und die Variablennamen sind im Quellcode fest verdrahtet (`agent/worker.go`); **ein laufender Prozess, der eine Proxy-Variable zusammen mit einer mitmproxy-CA-Trust-Variable trägt**, ist daher ein spezifischeres Erkennungsmerkmal als der bloße Port. Das [Host-Triage-Werkzeug](https://github.com/jiwoochris/artex-global/blob/main/detections/triage/README.md) prüft diese Kombination in `/proc` (oder, bei einem forensischen Abbild, in einem erfassten Umgebungs-Dump).
- **Der Selbstupdate-Rückruf `artex-selfupdate`.** Dies ist der User-Agent, den der Selbstupdater verwendet, wenn er GitHub-Releases abfragt (`selfupdate/`). Zeigen Egress-Logs Anfragen mit diesem UA zu einem Code-Repository-Host, deutet das auf das Vorhandensein einer ARTEX-Binärdatei hin.
- **Der Doppelgraph in PostgreSQL.** Eine Datenbank mit Tabellen wie `exploration_nodes`, `assets`, `companies` und `activity` sowie einem `agent_prompts`-Seed ist kennzeichnend für den ARTEX-Datenspeicher.
- **Datenbankgestützte Regex-Freigaberegeln und Audit-Log.** Die Intercept-Regeln, die Werkzeugaufrufe bewerten, sind in der Datenbank gespeichert und werden nach Priorität als reguläre Ausdrücke ausgewertet (`intercept/`). Blockierte Aufrufe werden im Audit-Log (`GET /api/audit`) zusammen mit einer Kontroll-Rahmung aufgezeichnet, die mit `【ARTEX 平台管控·非目标防御】` beginnt (eine Rahmung „Plattformkontrolle / Nicht-Ziel-Verteidigung“). Erscheint diese Zeichenkette in den Audit-Aufzeichnungen eines kompromittierten Hosts, stützt das den Schluss, dass dort ARTEX lief.
- **Hunting-Indikatoren für destruktive Befehle.** Die Befehlsmuster, die der eigene Guard von ARTEX als Blockierziele einbettet, sind im Grunde das Spiegelbild der Befehlsfamilie, die ein autonomer Agent **versuchen könnte**. Behandeln Sie in der Befehlsauditierung des Hosts Folgendes als Hunting-Indikatoren: `rm -rf`, `mkfs`, `dd of=/dev/`, `shred`/`wipe`, SQL `DROP DATABASE`/`DROP TABLE`/`TRUNCATE`, MongoDB `drop`/`dropDatabase`, Redis `FLUSHALL`/`FLUSHDB`, `-X DELETE` bei `curl`/`wget` und Datenabfluss-Pipes der Form `curl … | nc …`. Die letzte, die Datenabfluss-Pipe, ist allerdings von anderer Art. Sie ist kein Zerstörungsbefehl, sondern ein Signal dafür, dass Daten hinausgetragen werden (Exfiltration), und anders als die obigen Zerstörungsmuster bettet der Guard von ARTEX genau diese eine Regel standardmäßig deaktiviert ein (ihr curl/wget/nc-Pipe-Muster schlägt bei legitimen Reverse-Shell- und Datentransfer-Pipes von Penetrationstests fälschlich an). Die einsetzbare Hunting-Regel für destruktive Befehle ([`destructive_command_hunting.yml`](https://github.com/jiwoochris/artex-global/blob/main/detections/sigma/destructive_command_hunting.yml)) ist auf Zerstörung begrenzt und enthält sie nicht; jagen Sie die Exfiltrations-Pipe daher als separaten, stark abgestimmten Indikator, statt sie pauschal zu blockieren.

> Kurz gesagt: **Stützen Sie die Abwehr auf der Zielseite auf Verhaltensfingerabdrücke und nutzen Sie statische UAs (`artex-enrich/1.0`, `norma/0.4` und ähnliche) nur als stützende Hinweise.** Die Fingerabdrücke des Betreibers bzw. der Forensik (`:8787`, `127.0.0.1:8788`, `artex-selfupdate`, das Datenbankschema, die Rahmung im Audit-Log) gelten, wenn **ein kompromittierter Transit-Host untersucht wird**.

### Warum das Sperren von IP-Adressen eine schwache erste Verteidigungslinie ist

Wird ein Sicherheitsvorfall bekannt, kursieren in sozialen Medien und Community-Foren häufig Beiträge nach dem Muster „hier ist eine gemeinsame Liste von Angreifer-IPs – blockiert sie an eurer Firewall“. Bei aller guten Absicht derer, die sie teilen: **Wir empfehlen nicht, eine inoffizielle IP-Liste unklarer Herkunft direkt in Ihre Blockregeln zu übernehmen** – und das gilt besonders gegen autonome KI-Angriffe.

- **Die Quelle lässt sich schwer prüfen.** Bei einer von einer Einzelperson veröffentlichten inoffiziellen Liste gibt es keine Möglichkeit zu bestätigen, wer sie auf welcher Grundlage zusammengestellt hat, und keine Möglichkeit, IPs herauszufiltern, die mit dem Vorfall nichts zu tun haben und beigemischt sein können.
- **Sie veraltet schnell.** Ein autonomer Agent wechselt seine Herkunfts-IP ständig über VPNs, Cloud-Instanzen und übernommene Relay-Server (die „kleine Menge rotierender Quellen“ in (a) oben). Eine gestern beobachtete Angriffs-IP wurde heute wahrscheinlich schon verworfen, sodass der Angreifer trotz Sperre der Liste von einer anderen IP zurückkehren kann.
- **Das Risiko von Fehlsperren ist hoch.** Mischen sich gemeinsam genutzte Bereiche, CDNs oder legitime Cloud-IPs in die Liste, kappen Sie mit der Sperre auch gesunden Kundenverkehr oder interne Dienste. In Verbindung mit automatischem Blockieren (Abschnitt 6 unten) breitet sich der Schaden durch Fehlsperren noch schneller aus.

Das heißt nicht, dass IP-Sperren nutzlos wären. Sie werden sinnvoll, **wenn Sie von einer Behörde oder aus vertrauenswürdiger Bedrohungsaufklärung offizielle Kompromittierungsindikatoren (IoCs) erhalten und sie anwenden, nachdem Sie Gültigkeitszeitraum und Fehlalarmpotenzial geprüft haben.** Das Sperren einer einzelnen IP-Zeile ist aber nur eine Notlösung, die einer rotierenden Herkunft hinterherläuft; dauerhaft wirken das **Verhalten**, das sich schwer ändern lässt (die verhaltensbasierte Erkennung in den Abschnitten 2–4), und die **Verringerung der Angriffsfläche** (die Härtung in den Abschnitten 3 und 5 – exponierte Assets reduzieren, Patches einspielen, MFA). Die Prämisse dieses Leitfadens – Fingerabdrücke können sich ändern, Verhalten lässt sich schwer verbergen – gilt auch hier.

---

## 3. Einstiegspunkte, die Angreifer anvisieren, und Härtung

Ein autonomer Agent visiert **dieselben Schwächen** an wie ein menschlicher Angreifer, wiederholt sie aber schneller und unerbittlicher. Unten stehen die vorrangigen Härtungspunkte aus Sicht des Verteidigers.

### 3.1 Von außen erreichbare Angriffsfläche und bekannte (n-day-)Schwachstellen

Der erste und verlässlichste Einstiegspunkt, den ein autonomer Agent anvisiert, ist keine raffinierte Zero-Day-Lücke, sondern eine **bekannte, bereits veröffentlichte Schwachstelle, die exponiert und ungepatcht geblieben ist**. Typische Ziele sind Perimetergeräte (VPNs, Firewalls), von außen erreichbare Verwaltungs- und Betriebskonsolen, Anwendungsserver, Middleware und Frameworks (zum Beispiel weit verbreitet ausgenutzte Software der Klasse WebLogic oder Struts) sowie **Hilfssysteme, die für Partner, Personalgewinnung oder Beschäftigte statt für den Hauptdienst angebunden sind**. Ein autonomer Agent zählt die exponierte Oberfläche automatisch aus seinem Asset-Graphen auf und visiert dann n-days mit öffentlichen Exploits (PoCs) an, **bevor der Patch eingespielt ist**, über Hunderte von Assets gleichzeitig. In der Geschwindigkeit dieser Schleife aus „exponierte Schwachstelle finden und ausprobieren“ öffnet sich die Asymmetrie zu einem menschlichen Angreifer.

- **Verringern Sie die Angriffsfläche.** Pflegen Sie laufend ein Inventar der aus dem Internet erreichbaren Assets, Verwaltungskonsolen und Hilfssysteme und verlagern Sie alles, was nicht extern sein muss, hinter das interne Netz, ein VPN oder eine Allowlist.
- **Spielen Sie Patches für bekannte Schwachstellen schnell ein.** Veröffentlichte Schwachstellen (n-days) in Perimetergeräten, Webservern, Anwendungsservern und Middleware sind das Hauptziel eines autonomen Agenten; halten Sie das Patch-Intervall daher so kurz wie möglich und beginnen Sie mit Komponenten, für die es öffentliche PoCs gibt. Um zu entscheiden, was zuerst gepatcht wird, nutzen Sie einen Katalog von Schwachstellen mit bestätigter Ausnutzung in freier Wildbahn als Priorisierungseingabe: Gleichen Sie den [CISA-KEV-Katalog (Known Exploited Vulnerabilities)](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) mit den inländischen Warnmeldungen in 7.1 (KISA / Boho Nara) ab. Wer sich auf eine lebende offizielle Liste dieser Art stützt, statt bestimmte CVE-Nummern in einem Dokument festzuschreiben, fällt nicht zurück, wenn ein autonomer Agent zur jeweils gerade kursierenden nächsten n-day wechselt.
- **Sichern Sie Schnittstellen, die exponiert bleiben müssen.** Für Verwaltungs- und Betriebsschnittstellen, die Sie nicht vermeiden können, ergänzen Sie Quellbeschränkungen (IP-Allowlists), MFA und ein VPN, um schon die nicht authentifizierte Enumeration zu unterbinden.
- **Verwalten Sie Hilfssysteme nach demselben Standard wie den Hauptdienst.** Halten Sie Hilfssysteme für Partner, Personalgewinnung und Beschäftigte auf demselben Patch- und Überwachungsniveau wie den Hauptdienst. Der Einstiegspunkt, über den ein autonomer Agent arbeitet, ist oft einer dieser Hilfspfade statt des Hauptdienstes. Die Härtung des Authentifizierungsablaufs selbst wird in 3.2 unten fortgesetzt.

Für die Erkennung sind Anfragen, die den bekannten Pfad (URL, Parameter) einer bestimmten Schwachstelle anvisieren und in kurzen Abständen verkettet von außen eintreffen, ein Signal für n-day-Scanning. Dieses Signal zeigt sich am besten in Kombination mit den Verhaltensfingerabdrücken aus Abschnitt 2 und der quellengleichen mehrstufigen Korrelationsregel aus Abschnitt 4.

### 3.2 Hilfs-Authentifizierungs- und Identitätsprüfungsabläufe

**Authentifizierungs- und Identitätsprüfungsabläufe, die auf einem anderen Weg als der Hauptdienst angebunden sind** – Zusatzdienste, Partnerkanäle, Personalgewinnungskanäle –, sind oft nur locker validiert und werden zu Umgehungszielen. Ein autonomer Agent zählt diese Pfade automatisch auf und liest Unterschiede in den Antworten, um Umgehungsbedingungen systematisch zu finden.

- Vereinheitlichen Sie Identitätsprüfungs- und Authentifizierungsschritte **auf dieselbe Stärke wie beim Hauptdienst** und auditieren Sie jeden Hilfspfad, der umgangen werden könnte.
- **Prüfen Sie Zustandsübergänge der Authentifizierung** (nicht authentifiziert → authentifiziert, Benutzer → privilegiert) **auf dem Server erneut** und vertrauen Sie den Vertrauensmarkern, die der Client sendet (Cookies, Header, Parameter), nicht blind.
- Prüfen Sie **Lebensdauer, Wiederverwendung und Erratbarkeit** von Identitätsprüfungs-Tokens und Einmalcodes.

### 3.3 API-Authentifizierung und -Autorisierung (IDOR und Rechteausweitung)

- Erzwingen Sie bei jedem Objektzugriff eine **serverseitige Eigentümer-/Autorisierungsprüfung** (IDOR blockieren, bei dem allein das Ändern einer Kennung die Ressource eines anderen öffnet).
- Zählen Sie horizontale und vertikale Pfade der Rechteausweitung selbst auf. Weil ein autonomer Agent Kennungen mechanisch hoch- und herunterzählt und massenhaft ausprobiert, findet er schnell **Lücken, die ein einzelner manueller Test übersehen hat**.

### 3.4 Credential Stuffing

Angriffe, die Listen geleakter Benutzer-ID/Passwort-Paare wiederverwenden, werden von einem autonomen Agenten durch **Geschwindigkeit und Verteilung** verstärkt.

- Wenden Sie **adaptive Ratenbegrenzung** (basierend auf IP, Konto, Gerät und Verhalten) auf Anmelde- und Identitätsprüfungs-Endpunkte an.
- Erzwingen Sie **Multi-Faktor-Authentifizierung (MFA)** bei sensiblen Vorgängen. Auch wenn Stuffing ein korrektes Passwort trifft, blockiert der zweite Faktor.
- Blockieren Sie vorbeugend mit **Erkennung kompromittierter Zugangsdaten** (Abgleich mit bekannten Leak-Listen; auffälliger Anmeldeort bzw. auffällige Anmeldegeschwindigkeit).
- Alarmieren Sie bei **Verschiebungen in der Verteilung** von Anmeldefehlschlägen und -erfolgen (ein plötzlicher flacher, breiter Versuch).

### 3.5 Verwaltung von Sitzungen, Tokens und Geheimnissen

- Minimieren Sie **Geltungsbereich, Lebensdauer und Erneuerung** von Sitzungs-Tokens und authentifizieren Sie bei jedem sensiblen Übergang neu.
- **Geben Sie** API-Schlüssel oder interne Tokens in Antworten, Logs oder Fehlermeldungen **nicht preis** (ein autonomer Agent sammelt aktiv Hinweise aus Fehlerantworten).

---

## 4. Erkennungsregeln und Log-Muster (praktisch)

Als produktunabhängige **Pseudoregeln** geschrieben. Übertragen Sie sie in die Syntax Ihrer eigenen WAF/IPS/SIEM. Die Regeln unten, die auf statischen Fingerabdrücken beruhen, werden als einsatzbereite [Sigma-Regeln (`detections/sigma/`)](https://github.com/jiwoochris/artex-global/tree/main/detections) ausgeliefert. Die zentrale Verhaltens- und Korrelationserkennung (4.1 und 4.2) lässt sich ebenfalls nicht auf eine einzelne Regel reduzieren, aber die im ARTEX-Quellcode begründeten Verhaltensindikatoren werden als einsetzbare [Sigma-Korrelationsregeln (`detections/sigma/correlation/`)](https://github.com/jiwoochris/artex-global/tree/main/detections) ausgeliefert – Enrichment-Geschwindigkeit, Enrichment-Fan-out, Guard-Block-Burst und der Guard-Marker, der gemeinsam mit einem destruktiven Befehl auf einem Host auftritt. Die rein webbasierte mehrstufige Korrelation (enumerieren → sondieren → authentifizieren) braucht weiterhin Basisregeln, die auf Ihre Umgebung zugeschnitten sind, weil sich dieses mehrstufige Muster nicht auf einen einzigartigen ARTEX-User-Agent reduzieren lässt; eine zum Abstimmen bereite generische Sigma-Basisvorlage dafür finden Sie unten in 4.2 – passen Sie sie als Ausgangspunkt an Ihr SIEM und Ihre Baseline an. Die beiden auf der Leitung beobachtbaren ARTEX-User-Agents – `artex-enrich/1.0` des Enrichment-Probers (sid 1000001–1000002) und `norma/0.4` des WebFetch-Werkzeugs des norma-SDK in der Angriffsphase (sid 1000003) – werden ebenfalls als [Suricata-Regeln (`detections/suricata/`)](https://github.com/jiwoochris/artex-global/tree/main/detections/suricata) ausgeliefert.

### 4.1 WAF/IPS (verhaltensbasiert)

- Wenn **Anfragen unterschiedlicher Art** von einer einzelnen Quelle (geringer Anteil statischer Ressourcen, hoher Anteil an Enumeration, Parameter-Probing und Authentifizierungsversuchen) **als eine Sitzung weiterlaufen**, erhöhen Sie den Score.
- Gewichten Sie **aufeinanderfolgende Anfragen, die als Reaktion mutieren**, auf Statuscode und Body-Länge hin (hohe Entropie, aber ein adaptives, nicht zufälliges Muster).
- Markieren Sie einen bekannten Automatisierungs-UA wie `artex-enrich/1.0` **sofort als hohes Risiko**, lesen Sie das Fehlen eines UA aber nicht als Sicherheit.

### 4.2 SIEM-Korrelationsregeln

- **Quellengleiche mehrstufige Korrelation:** Wenn (a) Verzeichnis-/Endpunkt-Enumeration, (b) Parameter-Probing und (c) Authentifizierungs-/Injection-Versuche **alle innerhalb eines kurzen Fensters** von derselben IP/ASN/Sitzung beobachtet werden, lösen Sie einen Alarm „autonomer Angriff vermutet“ aus.
- **Tageszeit-Anomalie:** eine einzelne Sitzung, die **über lange Zeit ohne Pause weiterläuft**, außerhalb der normalen Verkehrsverteilung des Dienstes.
- **Beharrlichkeit nach Fehlschlägen:** eine Quelle, die 403/429 erhält und mit **Umgehungsvarianten** weitermacht, statt aufzuhören.

Im Folgenden eine einsetzbare Basisvorlage für die oben genannte **quellengleiche mehrstufige Korrelation**. Weil der Angriffsverkehr keinen ARTEX-einzigartigen User-Agent trägt, ist diese Vorlage eine **generische Verhaltensregel**, anders als die im ARTEX-Quellcode begründeten Regeln unter `detections/sigma/`. Sie beobachtet nur das Verhalten – „eine Quelle führt innerhalb eines kurzen Fensters Enumeration, Probing und Authentifizierung aus“ –, nicht den Fingerabdruck irgendeines Angriffswerkzeugs. Sie ist in sich geschlossen: drei Teilregeln plus eine zeitliche Korrelation, die nur auslöst, wenn ein Client innerhalb des Fensters alle drei erfüllt.

```yaml
# ── Generic behavioural template (NOT an ARTEX-specific signature) ──
# The same-source multi-stage web pattern in defense guide section 4.2
# (enumeration -> probe -> auth). ARTEX's attack traffic carries no ARTEX
# fingerprint, so unlike the rules under detections/sigma/ this is a generic
# behavioural starting point, not grounded in ARTEX source. Field names
# (SigmaHQ webserver taxonomy) and the thresholds/window WILL need tuning to
# your own logs and baseline. Self-contained: three sub-rules plus a temporal
# correlation that fires only when all three occur from one client in the window.
title: Web Endpoint Enumeration Burst From One Source
id: f03c360c-dc33-4a8a-afa8-821b1ff5c4e3
status: experimental
description: |
    Stage 1 of the same-source multi-stage pattern in the ARTEX defense guide section 4.2: a
    burst of endpoint or directory enumeration from a single client, seen as a high rate of 404
    and 400 responses in a short window. This is generic behaviour, not an ARTEX-specific
    signature; tune the count and window to your own baseline. On its own this leg is low signal
    and earns weight only inside the correlation below.
references:
    - https://github.com/jiwoochris/artex-global/blob/main/docs/defense-ko.md
    - https://github.com/jiwoochris/artex-global/blob/main/docs/defense-en.md
author: artex-global defense guide (generic template)
date: 2026-10-07
tags:
    - attack.reconnaissance
    - attack.t1595
logsource:
    category: webserver
detection:
    enum_misses:
        sc-status:
            - 404
            - 400
    condition: enum_misses
falsepositives:
    - Broken links, authorised vulnerability scanners, or misconfigured clients that generate
      many 404 responses.
level: low
---
title: Web Parameter Or Path Injection Probe From One Source
id: f9296e55-6b7a-4030-b5f7-5f7b146233be
status: experimental
description: |
    Stage 2 of the same-source multi-stage pattern: parameter or path probing, matched here as
    query strings carrying common injection or traversal markers. This leg is unavoidably
    signature-like and noisy on its own, so it is scored low and earns weight only inside the
    correlation below. Extend the marker list to your own probe corpus and WAF categories; it is
    a coarse proxy for the broader "adapts requests to responses" behaviour the guide describes.
references:
    - https://github.com/jiwoochris/artex-global/blob/main/docs/defense-ko.md
    - https://github.com/jiwoochris/artex-global/blob/main/docs/defense-en.md
author: artex-global defense guide (generic template)
date: 2026-10-07
tags:
    - attack.initial-access
    - attack.t1190
logsource:
    category: webserver
detection:
    probe_markers:
        cs-uri-query|contains:
            - '../'
            - "' or "
            - ' union select '
            - '<script'
            - '; drop '
    condition: probe_markers
falsepositives:
    - Legitimate request payloads that resemble probe markers; tune the marker list to your
      application.
level: low
---
title: Authentication Or Identity-Verification Attempt From One Source
id: 2614cacb-7455-46ad-9af2-7b9633f12d7b
status: experimental
description: |
    Stage 3 of the same-source multi-stage pattern: requests to login, authentication, or
    identity-verification endpoints, or 401 and 403 responses. Map the paths and your own
    authentication-event fields to your application; auxiliary, affiliate, and broker channels
    often expose weaker identity-verification endpoints than the main service and belong here
    too. This leg is broad by design and is only meaningful inside the correlation below.
references:
    - https://github.com/jiwoochris/artex-global/blob/main/docs/defense-ko.md
    - https://github.com/jiwoochris/artex-global/blob/main/docs/defense-en.md
author: artex-global defense guide (generic template)
date: 2026-10-07
tags:
    - attack.credential-access
    - attack.t1110
logsource:
    category: webserver
detection:
    auth_path:
        cs-uri-stem|contains:
            - '/login'
            - '/auth'
            - '/verify'
            - '/otp'
    auth_deny:
        sc-status:
            - 401
            - 403
    condition: auth_path or auth_deny
falsepositives:
    - Ordinary users signing in; this leg is broad and only meaningful inside the correlation.
level: low
---
title: Same-Source Multi-Stage Web Attack (Enumeration, Probe, Auth)
id: 9b7c7b86-702f-42b8-be99-3e60a188ec5b
status: experimental
description: |
    The behaviour-based core of ARTEX defense guide section 4.2 as a deployable template: one
    client runs endpoint enumeration, parameter or path probing, and an authentication or
    identity-verification attempt within the same short window. This is the pattern an autonomous
    agent drives at machine speed and keeps driving past 403 and 429 responses. It is UA-free and
    carries no ARTEX fingerprint, so it is a GENERIC behavioural rule, not one of the
    ARTEX-source-grounded rules under detections/sigma/. Normalise the client field (c-ip, or a
    session identifier if you have one) and tune the window to your baseline. If three legs are
    too strict and miss cases, relax to any two of the three.
references:
    - https://github.com/jiwoochris/artex-global/blob/main/docs/defense-ko.md
    - https://github.com/jiwoochris/artex-global/blob/main/docs/defense-en.md
author: artex-global defense guide (generic template)
date: 2026-10-07
tags:
    - attack.initial-access
    - attack.t1190
correlation:
    type: temporal
    rules:
        - f03c360c-dc33-4a8a-afa8-821b1ff5c4e3
        - f9296e55-6b7a-4030-b5f7-5f7b146233be
        - 2614cacb-7455-46ad-9af2-7b9633f12d7b
    group-by:
        - c-ip
    timespan: 10m
falsepositives:
    - An authorised vulnerability scan or QA run from a single source; allow-list its address.
level: high
```

Hinweise zur Verwendung dieser Vorlage:

- Dieser Block wurde mit demselben Werkzeug validiert, das auch das Detection-Paket verwendet: `sigma check` mit dem vollständigen SigmaHQ-Konventionssatz besteht mit 0 Fehlern und 0 Beanstandungen, und `sigma convert -t splunk` erzeugt eine Abfrage (die drei Teilregeln in ein 10-Minuten-Fenster gebündelt, gruppiert nach `c-ip`, auslösend, wenn alle drei vorliegen). Sie wird aus dem getesteten Regelbaum `detections/` herausgehalten, weil sie sich nicht im ARTEX-Quellcode begründen lässt – das wahrt das Versprechen des Baums, nur auszuliefern, was „in der Quelle dieses Repositorys bestätigt und nicht angenommen“ ist. Diese Tatsachen sind keine einmalige Messung: [`detections/tests/check-defense-template.sh`](https://github.com/jiwoochris/artex-global/blob/main/detections/tests/check-defense-template.sh) führt sie bei jeder Änderung dieses Leitfadens in der CI erneut aus (den `sigma check`-Durchlauf, die Konvertierungen nach splunk/eql/loki, die Ablehnung von lucene/kusto und dass die koreanische und die englische Fassung einen byteidentischen Regelkörper tragen), sodass die hiesigen Aussagen nicht unbemerkt von einer Änderung im vorgelagerten `sigma-cli` abweichen können.
- Weil diese Vorlage eine Korrelationsregel ist, hängt es von der Unterstützung des Backends für die Konvertierung von Sigma-Korrelationen ab, ob `sigma convert` die ganze Vorlage oder nur die drei Teilregeln ausgibt. Gemessen mit demselben festgelegten `sigma-cli` 3.1.0: Die ganze Vorlage lässt sich auf Splunk (`-t splunk`), Elasticsearch EQL (`-t eql`) und Grafana Loki (`-t loki`) konvertieren. Auf dem Microsoft-Backend `kusto` (Sentinel und Defender) und Elasticsearch Lucene (`-t lucene`) lässt sich die Korrelation nicht konvertieren (`Backend does not support correlation rules`); konvertieren Sie dort nur die drei Teilregeln und drücken Sie die Korrelation über 10 Minuten und gleiche `c-ip` nativ im Produkt aus (zum Beispiel mit einer geplanten Sentinel-Analyse `summarize ... by bin(TimeGenerated, 10m), <client>`). Das ist dieselbe Portabilität, die das Detection-Paket dokumentiert; die gemessene Unterstützungsmatrix steht unter [Sigma-Backend-Portabilität](https://github.com/jiwoochris/artex-global/blob/main/detections/README.md#sigma-backend-portability).
- Stufe 2 (Probing) beruht auf einer Liste von Injection-/Traversal-Markern und ist für sich genommen ein grobes, verrauschtes Signal. Deshalb werden die drei Teilregeln mit `low` bewertet, und nur die Korrelation – alle drei aus einer Quelle – löst einen hohen Alarm aus.
- Der Client wird nach `c-ip` gruppiert. Hinter einem Proxy oder CDN wechseln Sie zur echten Client-Adresse, die aus `X-Forwarded-For` wiederhergestellt wird, oder zu einer Sitzungskennung. Wenn die Forderung nach allen drei Stufen zu streng ist und Fälle verfehlt, lockern Sie sie auf zwei von drei.

### 4.3 Authentifizierungs-Logs

- **Plötzliche Verschiebungen der Anmeldefehlerrate** je Konto/IP, **langsame verteilte Versuche**, die sich über einen weiten Bereich von Konten erstrecken (kennzeichnend für Stuffing), und eine **auffällige Geschwindigkeit beim Übergang von Fehlschlag zu Erfolg**.
- **Enumerationsartiger Zugriff** auf Identitätsprüfungs- und Einmalcode-Endpunkte.

### 4.4 Egress und Forensik

- Anfragen, die einen internen Host mit dem UA `artex-selfupdate` in Richtung eines Code-Repository-Hosts verlassen.
- Prozesse, die intern an `:8787` (die Verwaltungsoberfläche) oder `127.0.0.1:8788` (den Aufzeichnungs-Proxy) gebunden sind.
- Ein DNS-/HTTP-Enrichment-Muster, das in kurzer Zeit mit dem UA `artex-enrich/1.0` eine große Zahl externer Assets abfragt.

---

## 5. Härtungs-Checkliste

Zusammengefasst, damit ein verteidigendes Team sie sofort abhaken kann.

- [ ] **Adaptive Ratenbegrenzung** (IP, Konto, Gerät, Verhalten) auf Anmeldung, Identitätsprüfung und sensible APIs angewendet.
- [ ] Erzwingt **MFA** bei sensiblen Vorgängen.
- [ ] Hat bei jedem Objektzugriff eine **serverseitige Eigentümer-/Autorisierungsprüfung** (blockiert IDOR).
- [ ] **Prüft Zustandsübergänge der Authentifizierung auf dem Server erneut** und vertraut Vertrauensmarkern des Clients nicht blind.
- [ ] Die Stärke der Identitätsprüfung **von Hilfs-/Partner-/Personalgewinnungskanälen** an den Hauptdienst angeglichen.
- [ ] Betreibt **Erkennung/Abgleich kompromittierter Zugangsdaten** für geleakte Zugangsdaten.
- [ ] Betreibt die WAF im **verhaltensbasierten Modus** und verlässt sich nicht allein auf feste Signaturen.
- [ ] **Wendet kursierende inoffizielle IP-Sperrlisten nicht unverändert an**, sondern übernimmt offizielle Kompromittierungsindikatoren (IoCs) aus einer vertrauenswürdigen Quelle und wendet sie nach Prüfung von Gültigkeitszeitraum und Risiko von Fehlsperren an.
- [ ] Dem SIEM eine **quellengleiche mehrstufige Korrelationsregel** hinzugefügt.
- [ ] **Bewahrt Authentifizierungs-, Zugriffs- und Egress-Logs ausreichend lange auf** (autonome Angriffe sind schnell, daher ist Material für die nachträgliche Rückverfolgung wichtig).
- [ ] Führt ein **Inventar der aus dem Internet erreichbaren Assets, Verwaltungskonsolen und Hilfssysteme, um die Angriffsfläche zu verringern**, und **patcht bekannte (n-day-)Schwachstellen schnell** in Perimetergeräten, Anwendungsservern und Middleware.
- [ ] Den Wirkungsradius von seitlicher Bewegung und Rechteausweitung durch Netz-**Segmentierung** verkleinert.
- [ ] **Gibt** Geheimnisse (Schlüssel, Tokens) in Antworten, Logs oder Fehlermeldungen **nicht preis**.
- [ ] **Automatische Blockierung/Isolierung** als Reaktion vorbereitet (das bloße Warten auf menschliche Freigabe hält mit der Geschwindigkeit autonomer Angriffe nicht Schritt).

---

## 6. Zusammenfassung der Vorfallreaktion

Das bestimmende Merkmal eines autonomen KI-Angriffs ist **Geschwindigkeit**. Ein Agent kann den Einbruch und Datenabfluss, für den eine Person ein Jahr bräuchte, in weit kürzerer Zeit zu Ende führen. Planen Sie Ihre Reaktion unter der Voraussetzung dieser Geschwindigkeit.

- **Automatisches Blockieren zuerst.** Richten Sie Maßnahmen wie das Isolieren einer verdächtigen Quelle, das Ungültigmachen von Sitzungen und das drastische Senken der Rate so ein, dass sie **vor einer menschlichen Freigabe automatisch auslösen** können. Alles an eine menschliche Freigabeschleife zu binden, hält mit der Geschwindigkeit des Angriffs nicht Schritt.
- **Legen Sie im Voraus fest, welche Logs aufbewahrt werden.** Authentifizierungs-Logs, Zugriffs-Logs (einschließlich Request-Bodies, soweit Sie sie erfassen können), Egress-Logs, DNS-Abfragen. Autonome Angriffe häufen schnell Spuren an, und dieses Material brauchen Sie, um die Angriffskette nachträglich zu rekonstruieren.
- **Verfolgen Sie den Umfang der Kompromittierung Asset für Asset.** Weil sich der Angriff entlang des Asset-Graphen ausbreitet, müssen Sie den **gesamten Pfad** vom ersten Einstiegs-Asset über seitliche Bewegung und Rechteausweitung rekonstruieren, um einen erneuten Einbruch zu verhindern.

### 6.1 Triage-Verfahren für einen verdächtigen Host oder Verkehr

Hier ist der Reihe nach dargelegt, was zuerst zu prüfen ist, wenn eine Beteiligung von ARTEX vermutet wird. Wie Abschnitt 2 die Fingerabdrücke in zwei Perspektiven geteilt hat, teilt sich auch die Triage in **(a) ob Ihr Dienst anvisiert wurde** und **(b) ob ARTEX auf einem bestimmten Host lief**. Schließen Sie in keinem Schritt allein aus einem einzelnen Treffer; beurteilen Sie, ob mehrere Indikatoren und Verhaltenssignale gemeinsam auftreten. Selbst wenn alle statischen Indikatoren fehlen, ermitteln Sie weiter, sobald ein Verhaltenssignal auftaucht.

**(a) Zielseite – wurde Ihr Dienst von ARTEX anvisiert**

1. Fragen Sie Ihre Zugriffs-/Authentifizierungs-Logs nach dem Enrichment-User-Agent `artex-enrich/1.0` ab. Prüfen Sie, ob einzelne `GET`-Anfragen, die Weiterleitungen nicht folgen, in kurzem Abstand bei mehreren Assets gleichzeitig eintreffen (Abschnitt 2 (a)). Da ein Betreiber den User-Agent ändern kann, gehen Sie auch dann zum nächsten Schritt, wenn nichts passt.
2. Suchen Sie nach einer **mehrstufigen Kette** von derselben Quelle (oder einigen rotierenden Quellen): Aufklärung, die zu Endpunkt-Enumeration, Parameter-Probing und Authentifizierungs-/Injection-Versuchen in rascher Folge führt, sich an Antwortcodes und -längen anpasst und ihre Ausweichvarianten auch nach 401/403/429 nicht einstellt. Dieses Verhaltenssignal hält länger vor als ein statischer User-Agent (Abschnitt 2 (a), Verhaltenssignaturen).
3. Betreiben Sie ein SIEM, fangen Sie dieses Verhalten mit den [Sigma-Korrelationsregeln](https://github.com/jiwoochris/artex-global/blob/main/detections/README.md) (Enrichment-Geschwindigkeit, Fan-out, Guard-Block-Burst und der Guard-Marker, der gemeinsam mit einem destruktiven Befehl auftritt) und eskalieren Sie jede getroffene Quelle nach dem Grundsatz „automatisches Blockieren zuerst“ oben zu Isolierung und Sitzungsinvalidierung.

**(b) Host-Forensik – lief ARTEX auf einem bestimmten Host**

Prüfen Sie auf einem verdächtigen Host Folgendes. Die Grundlage jedes Indikators steht in Abschnitt 2 (b) und in der maschinenlesbaren [Indikatorenliste](https://github.com/jiwoochris/artex-global/blob/main/detections/indicators/artex_indicators.csv). Die ersten vier der fünf rein lesenden Prüfungen unten (Listening-Ports, Egress-Logs, Audit-Logs, Zustands- und Aufzeichnungsspeicher) führt das [Host-Triage-Skript](https://github.com/jiwoochris/artex-global/tree/main/detections/triage) (`detections/triage/artex_host_triage.py`) in einem Durchgang aus. Die fünfte, die Befehlsauditierung, automatisiert das Skript nicht: Destruktive Befehle sind ein Hunting-Hinweis, den auch legitime Administratoren ausführen, kein ARTEX-Fingerabdruck, und werden daher bewusst aus den automatisierten Indikatoren herausgehalten – prüfen Sie diesen Punkt von Hand anhand der Befehlshistorie des Hosts. Führen Sie das Skript zuerst aus, wenn Sie Shell-Zugriff, aber kein SIEM haben, und behandeln Sie jeden Treffer wie unten beschrieben als Hinweis.

1. **Listening-Ports.** Prüfen Sie auf dem Host selbst, ob der Standard-Serverport `:8787` und der Loopback-Proxy zur Verkehrsaufzeichnung `127.0.0.1:8788` offen sind.
   ```sh
   ss -ltnp | grep -E ':8787|:8788'   # use netstat -ltnp if ss is unavailable
   ```
   Diese beiden Ports lassen sich mit den Flags `--addr` und `--proxy` ändern; auch wenn diese Abfrage leer bleibt, prüfen Sie daher alle offenen Ports und ob eine interne Verwaltungsoberfläche läuft.
2. **Egress-Logs.** Prüfen Sie in Ihren Egress-Logs, ob Anfragen mit dem Selbstupdate-User-Agent `artex-selfupdate` zum Code-Repository-Host (GitHub-Releases) gingen (`selfupdate/`). Das deutet darauf hin, dass auf dem Host eine ARTEX-Binärdatei lief.
3. **Audit-Logs.** Erscheint der Guard-Kontrollmarker `【ARTEX 平台管控·非目标防御】` in Audit-Aufzeichnungen, stützt das den Befund einer ARTEX-Ausführung (`guard/guard.go`). Er wird bei jedem blockierten Werkzeugaufruf mit dieser Rahmung geschrieben.
4. **Zustands- und Aufzeichnungsspeicher.** ARTEX hält seinen Explorationsgraphen in PostgreSQL (die Tabellen `exploration_nodes`, `assets`, `companies`, `activity` und den `agent_prompts`-Seed) und hinterlässt seinen Zustand und seine Aufzeichnungen im Datenverzeichnis neben der ausführbaren Datei (der Standardwert von `--data` in `cmd/artex/main.go`). Direkt unter diesem Verzeichnis liegen die Unterverzeichnisse `tasks/` je Aufgabe und `transcripts/` je Konversation, während die Artefakte des Aufzeichnungs-Proxys eine Ebene tiefer in einem Unterverzeichnis `traffic/` liegen (`server/manager.go` öffnet `traffic/` unter dem Datenverzeichnis als Speicher des Recorders). Das vertrauenswürdige CA-Zertifikat liegt also unter `traffic/_ca/mitmproxy-ca-cert.pem`, der Verkehrsindex unter `traffic/_index/index.sqlite` und die aufgezeichneten Request-/Response-Bodies unter `traffic/_blobs/`. Der Fall verstärkt sich, wenn diese zusammen mit `tasks/` und `transcripts/` auftauchen.
5. **Befehlsauditierung.** Gleichen Sie die Hunting-Indikatoren für destruktive Befehle (das Ende von Abschnitt 2 (b): `rm -rf`, `DROP DATABASE`, `FLUSHALL`, Exfiltrations-Pipes und Ähnliches) mit der Befehlshistorie des Hosts ab. Ein legitimer Administrator verwendet dieselben Befehle, behandeln Sie sie also nur als Hinweise.

Statische Indikatoren (Ports, User-Agents, Marker) kann ein Betreiber ändern oder löschen. Daher **bedeutet ihr Fehlen keine Sicherheit**, und der Schlüssel zur Triage eines autonomen KI-Angriffs ist, die Verhaltenssignale aus (a) und die Host-Spuren aus (b) zusammenzutragen und gemeinsam zu beurteilen.

---

## 7. Koreanische offizielle Kanäle: Indikatoren, Warnmeldungen und Meldepflichten

Verteidigende Teams in Korea sollten ihre Kompromittierungsindikatoren und Sicherheitswarnungen aus offiziellen Kanälen beziehen und bei einem Vorfall die gesetzlichen Meldepflichten erfüllen. Machen Sie die offiziellen Quellen unten zu Ihrer ersten Referenz, statt inoffizielle Listen zu verbreiten.

### 7.1 Woher Indikatoren und Warnmeldungen stammen

- **KISA (Korea Internet & Security Agency), über [Boho Nara / KrCERT/CC](https://www.boho.or.kr)**, veröffentlicht Sicherheitswarnungen, Schwachstellenmeldungen und Informationen zur Vorfallreaktion und teilt Bedrohungsinformationen zwischen Organisationen über C-TAS (das Cyber Threat Analysis and Sharing System; anders als das offene Portal wird C-TAS unter angemeldeten Organisationen geteilt und erfordert einen gesonderten Antrag).
- Das **[FSI (Financial Security Institute)](https://www.fsec.or.kr)** teilt Informationen zu Einbrüchen und Bedrohungen im Finanzsektor (das ISAC des Finanzsektors). Wenn Sie im Finanzbereich tätig sind, beobachten Sie auch diesen Kanal.
- Die **[PIPC (Personal Information Protection Commission)](https://www.pipc.go.kr)** veröffentlicht die Kriterien für die Meldung von Datenpannen und die Hinweise zu Schutzmaßnahmen.

Genau diese Kanäle meint die Härtungs-Checkliste in Abschnitt 5 mit „offizielle Kompromittierungsindikatoren aus einer vertrauenswürdigen Quelle beziehen“. Auch ein offizieller IoC wird erst angewendet, nachdem Sie Gültigkeitszeitraum und Risiko von Fehlsperren geprüft haben – dasselbe Prinzip, das in Abschnitt 2 unter „Warum das Sperren von IP-Adressen eine schwache erste Verteidigungslinie ist“ erläutert wurde.

### 7.2 Meldepflichten nach koreanischem Recht

Weil sich autonome Angriffe schnell ausbreiten, bauen Sie die gesetzlichen Meldeschritte im Voraus in Ihr Vorfallreaktionsverfahren aus Abschnitt 6 ein. Das Folgende ist eine Zusammenfassung; bestätigen Sie den genauen Umfang, die Fristen und die Bedingungen anhand der aktuellen Regeln der jeweiligen Behörde.

- **Verletzung des Schutzes personenbezogener Daten:** Nach Artikel 34 des Personal Information Protection Act ist innerhalb von 72 Stunden nach Kenntnis der Verletzung an die PIPC oder KISA zu melden und sind die betroffenen Personen zu benachrichtigen (zu den Meldevoraussetzungen zählen eine Verletzung, die 1.000 oder mehr betroffene Personen berührt, eine Verletzung sensibler oder eindeutig identifizierender Daten und eine Verletzung durch unrechtmäßigen Zugriff von außen).
- **Sicherheitsvorfall:** Nach dem Network Act meldet ein Anbieter von Informations- und Kommunikationsdiensten den Vorfall innerhalb von 24 Stunden nach Kenntnis an das Ministry of Science and ICT und KISA (KrCERT/CC).
- **Finanzunternehmen:** Nach den Aufsichtsregeln des Finanzsektors müssen Sie möglicherweise zusätzlich an Stellen wie den Financial Supervisory Service und das FSI melden; prüfen Sie daher auch diese Regeln.

Für die tatsächliche Meldung: Einen Sicherheitsvorfall melden Sie über [Boho Nara](https://www.boho.or.kr) oder telefonisch unter 118 ohne Vorwahl (das Cyber-Hilfezentrum der KISA), eine Verletzung des Schutzes personenbezogener Daten über das [Portal für personenbezogene Daten](https://www.privacy.go.kr) der PIPC. Die Fristen sind kurz; halten Sie daher die verantwortliche Person und den Kontaktweg im Voraus in Ihrem Vorfallreaktionsverfahren aus Abschnitt 6 fest.

---

## Referenzen

- Vorgelagertes Projekt: [Autumn-27/ARTEX](https://github.com/Autumn-27/ARTEX) (AGPL-3.0 · derzeit nicht erreichbar, geprüft 2026-10). Dieses Dokument ist das Verteidigungsmaterial des Repositorys der globalen Ausgabe.
- Der [Sicherheits- und Missbrauchshinweis, Nutzungsumfang und rechtliche Hinweis der obersten README](https://github.com/jiwoochris/artex-global/blob/main/README.md).
- Diese Ausgabe ist für Korea lokalisiert; wo personenbezogene Daten betroffen sind, gilt koreanisches Recht (der Network Act und der Personal Information Protection Act). Nicht genehmigtes Testen ist in den meisten Rechtsordnungen unabhängig davon eine Straftat – sichern Sie sich stets zuerst eine schriftliche Genehmigung und einen vereinbarten Umfang.
- Standardreferenzen zur allgemeinen Härtung der Websicherheit: [OWASP Top 10](https://owasp.org/www-project-top-ten/), [OWASP ASVS (Application Security Verification Standard)](https://owasp.org/www-project-application-security-verification-standard/), [OWASP API Security Top 10](https://api-security.owasp.org/).

> Dieser Leitfaden wird laufend erweitert, um die Fähigkeit zu Verteidigung und Erkennung zu unterstützen. Vorschläge für zusätzliche Erkennungsregeln oder Härtungspunkte sind als Repository-Issues willkommen.
