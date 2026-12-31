# Licenses and third-party components

Copyright © 2026 Kohei Ishii

## Software

Blemen is free software. You may redistribute it and modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License or (at your option) any later version (`GPL-3.0-or-later`). This grant covers the original Python package and command-line interface, tests, example programs, code snippets, and build and configuration files.

Blemen comes with no warranty, including any implied warranty of merchantability or fitness for a particular purpose. See `COPYING` for the full terms.

## Documentation and gallery

The original prose in the README, guides and examples, the BibTeX and CFF citation files, and the nine original Blender illustrations in `docs/gallery/` are licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) (`CC-BY-4.0`) to the extent that the author holds the rights. See `licenses/CC-BY-4.0.txt` for the full terms. Third-party material retains its own terms.

When sharing these materials under CC BY 4.0, credit the author, retain applicable notices, link to the source and license, and indicate any changes. Here is a sample credit for a cropped image.

> Cropped from the gallery in Blemen 0.1.0, © 2026 Kohei Ishii. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The source archive includes the gallery. The Python wheel includes the README in its metadata and both citation files. The package metadata uses `GPL-3.0-or-later AND CC-BY-4.0` because each distribution contains both software and documentation.

## Your figures

Rendering your own data with Blemen does not by itself place your output under either license. You may use your original figures in publications and presentations. Software citation is appreciated and voluntary. Check the terms of any third-party inputs you use.

## Rendering and redistribution

Blemen imports `bpy` and `bmesh` in the Python process that renders each scene. The package manager installs `bpy` separately. Neither the source archive nor the Python wheel bundles Blender binaries. Blender and its Python API are subject to the [GNU General Public License](https://www.blender.org/about/license/). If you redistribute Blemen and Blender as a single combined program, follow the applicable GPL terms for the combined work, including the requirements for notices and corresponding source. See [GPLv3, sections 4–6](https://www.gnu.org/licenses/gpl-3.0.html).

Blender is a registered trademark of the Blender Foundation. Blemen is an independent project and is not affiliated with or endorsed by the Blender Foundation.

## Scientific data and illustrations

The Atomic Simulation Environment (ASE) provides structures, file formats, the periodic table layout, covalent radii and Jmol colours. Blemen reads the colours from ASE at runtime. NumPy, SciPy and spglib support geometry and symmetry. Pillow assembles images and places labels. The example generator constructs idealized structures with ASE.

The two crystal atlas plates are original Blender renders. The models draw on the [AFLOW Library of Crystallographic Prototypes, Part 1](https://doi.org/10.1016/j.commatsci.2017.01.017) via pymatgen 2025.5.28. The atlas index in the source archive (`docs/atlas.md`) identifies the three models with revised parameters and their sources. The split spheres illustrate hypothetical substitutions. The source archive includes the finished illustrations and index. Neither distribution includes a crystal database, third-party coordinate files, external font files or third-party palette tables.
