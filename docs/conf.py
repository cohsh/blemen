"""Sphinx configuration for Blemen docs."""
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

project = "Blemen"
author = project
html_show_copyright = False
html_show_sphinx = False
release = tomllib.loads((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
version = ".".join(release.split(".")[:2])

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "myst_parser",
]

source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}
master_doc = "index"
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "furo"

autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
}
autodoc_typehints = "description"
napoleon_google_docstring = True
napoleon_numpy_docstring = True

myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "fieldlist",
]
myst_heading_anchors = 3

html_domain_indices = False
html_copy_source = False
html_show_sourcelink = False
html_title = f"{project} {release}"
html_theme_options = {
    "light_css_variables": {"color-brand-primary": "#075f68", "color-brand-content": "#075f68"},
    "dark_css_variables": {"color-brand-primary": "#75dbd4", "color-brand-content": "#75dbd4"},
}


def gallery_styles(app, pagename, templatename, context, doctree):
    if pagename != "gallery":
        return
    context["metatags"] += """<style>
        .crystal-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.1rem}
        .crystal-grid figure {margin:0;min-width:0}
        .crystal-grid img {width:100%;height:auto;border-radius:0.45rem}
        .crystal-grid figcaption {text-align:left;font-size:.94rem;line-height:1.5}
        .crystal-grid figure a {display:block}
        @media (max-width:640px) {.crystal-grid {grid-template-columns:1fr}}
    </style>"""


def setup(app):
    app.connect("html-page-context", gallery_styles)
