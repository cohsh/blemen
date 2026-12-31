# Blemen

Blemen renders crystal structures, regular polyhedra and 3D periodic tables as PNG files with Blender.

[Installation](installation.md) · [First figure](quickstart.md) · [Choose a task](#choose-a-task) · [Gallery](gallery.md) · [Citation](#citing-blemen)

```{image} gallery/atlas-mixed.png
:name: crystal-atlas
:alt: Ten rows of crystal models spanning all 14 Bravais lattices with split spheres on mixed sites
:width: 100%
:align: center
:target: atlas.html
```

The [crystal atlas](atlas.md) identifies all 100 parent structures. Compare the two plates to find the 20 panels with illustrative mixed occupancies.

## Choose a task

| I want to… | Start here |
| --- | --- |
| Render a CIF file | [Use your own CIF](quickstart.md#use-your-own-cif) |
| Draw a regular solid without a CIF | [Choose a polyhedron](subcommands.md#cage) |
| Render a sample structure | [Draw rock salt](quickstart.md#generate-sample-structures) |
| Show the MgF₆ octahedron in KMgF₃ | [Adjust the view and add bonds](quickstart.md#reveal-the-centre-of-the-perovskite) |
| Show partial occupancies | [Draw a mixed site](overlays.md#mixed-sites) |
| Highlight elements without a CIF | [Draw a periodic table](periodic-table.md#highlight-elements) |
| Use an ASE structure in a script | [From Python](quickstart.md#from-python) |
| Cite Blemen in a paper | [Citation and BibTeX](#citing-blemen) |

For individual examples and a side-by-side comparison of the Cycles and EEVEE engines, see the [gallery](gallery.md).

```{toctree}
:hidden:
:maxdepth: 2

installation
quickstart
subcommands
overlays
periodic-table
gallery
atlas
api
```

## Contributions

```{include} ../README.md
:start-after: "## Contributions"
:end-before: "## Citing Blemen"
```

## Citing Blemen

```{include} ../README.md
:start-after: "## Citing Blemen"
:end-before: "## Development"
```

{download}`Download BibTeX <../CITATION.bib>` · {download}`Download CITATION.cff <../CITATION.cff>`

```{literalinclude} ../CITATION.bib
:language: bibtex
```

## Licenses and third-party components

```{include} ../NOTICE.md
:start-after: "# Licenses and third-party components"
:heading-offset: 1
```

(blemen-license)=
### License texts

- {download}`GNU General Public License, version 3 <../COPYING>` (or any later version)
- {download}`Creative Commons Attribution 4.0 International <../licenses/CC-BY-4.0.txt>`

Documentation built with Sphinx and the Furo theme.
