# Sphinx-Konfiguration: ARTEX-Abwehrdoku (Read the Docs), Aufbau wie die IAM-Doku.
# Markdown-Quellen über MyST. Build: sphinx-build -b html docs docs/_build/html

project = "ARTEX: Erkennung und Abwehr"
author = "neo-artex"
copyright = "2026, neo-artex. Inhalte nach jiwoochris/artex-global (AGPL-3.0)"
release = "0.1"

language = "de"

extensions = [
    "myst_parser",
    "sphinx_copybutton",
]

# MyST-Erweiterungen: Doppelpunkt-Fences (:::{note}), Aufgabenlisten (- [ ])
myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "tasklist",
]

# Tiefe der automatisch erzeugten Anker-Slugs für Querverweise auf Überschriften
myst_heading_anchors = 3

exclude_patterns = [
    "_build",
    "Thumbs.db",
    ".DS_Store",
]

html_theme = "sphinx_rtd_theme"
html_title = "ARTEX-Doku"
html_theme_options = {
    "navigation_depth": 4,
    "collapse_navigation": False,
}
html_static_path = ["_static"]
html_css_files = ["custom.css"]
# Lizenztext wird unveraendert neben die Seiten gelegt (Link: LICENSE.txt)
html_extra_path = ["LICENSE.txt"]
