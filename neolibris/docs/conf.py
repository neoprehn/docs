"""Sphinx-Konfiguration der Neolibris-Doku (Stil wie die IAM-Doku: sphinx_rtd_theme, MyST-Markdown)."""

project = "Neolibris"
copyright = "2026, Mirko Prehn"
author = "Mirko Prehn"
language = "de"

extensions = ["myst_parser", "sphinx_copybutton"]
source_suffix = {".md": "markdown"}
root_doc = "index"
exclude_patterns = ["_build", "praesentationen", "requirements.txt", "mcp-vorlage.json"]

myst_enable_extensions = ["colon_fence", "deflist"]
myst_heading_anchors = 3

html_theme = "sphinx_rtd_theme"
html_title = "Neolibris – Literatur-Wissensgraph"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_theme_options = {
    "navigation_depth": 3,
    "collapse_navigation": False,
    "sticky_navigation": True,
    "titles_only": False,
}
