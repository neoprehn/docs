# ARTEX: Erkennung und Abwehr

Deutsche Dokumentation zur **Abwehr und Erkennung autonomer KI-Angriffe** am Beispiel von ARTEX, einem
autonomen Penetrationstest-System auf Basis mehrerer KI-Agenten. Die Texte richten sich an
**Verteidiger**: Sie erklären, woran sich ein solcher Angriff erkennen lässt und wie man sich dagegen
härtet. Sie sind keine Anleitung zum Angreifen.

Die Doku ist in zwei Teile gegliedert:

- **Abwehr und Erkennung**: Unterschiede zu klassischen Scannern, beobachtbare Fingerprints,
  Härtung, Erkennungsregeln und Vorfallreaktion.
- **Technik**: Entwurfsdokument zur Verknüpfung von Schwachstellen mit aufgezeichnetem Verkehr.

:::{admonition} Einsatzgrenze
:class: important

Nutzen Sie das Wissen nur, um Systeme zu schützen, die Ihnen gehören oder für die Sie eine
ausdrückliche schriftliche Genehmigung zum Testen haben.
:::

```{toctree}
:maxdepth: 2
:caption: Abwehr und Erkennung

defense
```

```{toctree}
:maxdepth: 2
:caption: Technik

finding-traffic-evidence
```

## Herkunft und Lizenz

Das Projekt ist ein Fork von [jiwoochris/artex-global](https://github.com/jiwoochris/artex-global);
ursprünglich stammt es von [Autumn-27/ARTEX](https://github.com/Autumn-27/ARTEX). Die Seiten sind
Übersetzungen der englischen Originale aus dem Verzeichnis `docs/`. Auf jeder Seite steht, aus welcher
Datei und von welchem Commit-Stand übersetzt wurde. Maßgeblich sind die Originale.

ARTEX steht unter der **GNU Affero General Public License, Version 3 (AGPL-3.0)**.
Den [Lizenztext](LICENSE.txt) finden Sie im Original.
