# Blemen

**Render crystal structures, regular polyhedra and 3D periodic tables with Blender.**

[Installation](#installation) · [Usage](#usage) · [Gallery](#gallery) · [3D periodic table](#3d-periodic-table) · [Citation](#citing-blemen)

[![Ten rows of crystal structures rendered with Blender Cycles, from elemental solids to low-symmetry compounds](docs/gallery/atlas-mixed.png)](docs/atlas.md)

**100 crystal structure types.** Each row explores a structural family. Split spheres show illustrative mixed occupancies in 20 panels. Colours vary between panels. See the [parent structures](docs/gallery/atlas-parents.png) or use the [panel index](docs/atlas.md) to identify a structure, its space group and the sources of the model.

## Installation

Use **Python 3.11** for the steps below. If you have a checkout of Blemen 0.1.0, open its top-level folder and follow the source instructions. Otherwise, choose one of these two packages.

| What you want to do | What to download | Where to open a terminal |
| --- | --- | --- |
| Follow the examples or run the gallery scripts | `blemen-0.1.0.tar.gz` | Extract it and enter the folder containing `pyproject.toml` and `examples/`. |
| Use your own CIF files or draw a periodic table | `blemen-0.1.0-py3-none-any.whl` | Open the folder containing the downloaded wheel. |

On macOS or Linux, create and activate a virtual environment in that folder.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
```

On Windows, see the [PowerShell instructions](docs/installation.md#windows-powershell). Blemen uses Blender's Python module (`bpy`). The installer downloads it along with the other dependencies. You do not need to open the Blender desktop application.

Install Blemen using **one** of the following commands.

**Source archive or checkout**

```sh
python -m pip install .
```

**Downloaded wheel**

```sh
python -m pip install ./blemen-0.1.0-py3-none-any.whl
```

Run `blemen --help`. You should see `render`, `periodic-table` and `cage`. If installation fails or the command is missing, see [Installation and troubleshooting](docs/installation.md#troubleshooting).

## Usage

Start with a crystallographic information file (CIF) or an `Atoms` object from the Atomic Simulation Environment (ASE). You can show bonds, coordination polyhedra and mixed sites, or draw a 3D periodic table without an input file.

### First figure

**Have a CIF file?** Replace `structure.cif` with its path. Keep the quotes if the path contains spaces.

```sh
blemen render "structure.cif" --samples 8 --canvas-width 640 -o crystal.png
```

Open `crystal.png` in the current folder. Blemen selects the view automatically. The `render` command uses Cycles by default and can run on a CPU.

**No CIF file yet?** Draw a regular tetrahedron. This command works with either installation.

```sh
blemen cage --canvas-width 480 -o cage.png
```

Open `cage.png` to see four blue vertices and a grey marker at the centre. The six lines show the edges of the tetrahedron. For a different solid, add `--shape cube`, `--shape octahedron`, `--shape dodecahedron` or `--shape icosahedron`.

### Render a sample crystal

From the source folder, run the generator once. It creates `demo/salt.cif` (NaCl) and `demo/fluoride.cif` (KMgF₃). If you already have these files, skip the first line.

```sh
python examples/make_inputs.py demo
blemen render demo/salt.cif --samples 8 --canvas-width 640 --material glossy -o demo/salt.png
```

Open `demo/salt.png`. Violet spheres mark Na and green spheres mark Cl. Add `--legend right` for a colour key. Next, [draw the MgF₆ octahedron in KMgF₃](docs/quickstart.md#reveal-the-centre-of-the-perovskite) or [show mixed Na and K sites](#rock-salt-and-mixed-sites).

### Choose a command

| Task | Input | Command |
| --- | --- | --- |
| Draw a unit cell | One CIF | [`blemen render`](docs/subcommands.md#render) |
| Highlight elements or compare values | Element symbols or values | [`blemen periodic-table`](docs/periodic-table.md) |
| Draw any of the five regular solids | No input file | [`blemen cage`](docs/subcommands.md#cage) |

Use `-o` to choose a PNG filename. For command-specific help, run `blemen render --help` or replace `render` with another command. For a Python example using an ASE structure, see [From Python](docs/quickstart.md#from-python).

## Gallery

| **Cycles** · KMgF₃ | **EEVEE** · Same cell and camera |
| --- | --- |
| [![Blue corner sites and a transparent orange octahedron rendered in Cycles](docs/gallery/fluoride-cycles.png)](docs/gallery/fluoride-cycles.png) | [![The same octahedron rendered in EEVEE](docs/gallery/fluoride-eevee.png)](docs/gallery/fluoride-eevee.png) |
| **Rock salt** · Two-colour bonds | **Diamond** · Tetrahedral network |
| [![Teal and silver sodium chloride lattice](docs/gallery/salt.png)](docs/gallery/salt.png) | [![Diamond carbon network in a cubic cell](docs/gallery/diamond.png)](docs/gallery/diamond.png) |
| **Mixed sites** · Na 65%, K 35% | **Graphene** · Selected carbon |
| [![Occupancy fractions on each cation sphere](docs/gallery/occupancy.png)](docs/gallery/occupancy.png) | [![Gold halo highlighting one carbon site](docs/gallery/layers.png)](docs/gallery/layers.png) |

The [gallery script](examples/gallery.py) constructs these six scenes from idealized cells. The first two use identical geometry, orientation and lighting. Open each image for the full resolution.

### Recreate the six examples

From the source folder, run the first command for Cycles. Run the second if your graphics environment supports EEVEE.

```sh
python examples/gallery.py figures --case fluoride-cycles
python examples/gallery.py figures --case fluoride-eevee
```

Omit `--case` to render all six images. The gallery uses a 6:5 aspect ratio and fixed margins. By default, `blemen render` fits the frame to the structure automatically.

### Rock salt and mixed sites

Use `demo/salt.cif` from the [sample crystal](#render-a-sample-crystal) to show 65% Na and 35% K on the same sites. The sectors show average occupancy. The CIF file stays unchanged.

```sh
blemen render demo/salt.cif --samples 16 --material glossy \
  --occupancy 'Na=Na:0.65,K:0.35' -o demo/mixed.png
```

## 3D periodic table

[![A graphite-grey periodic table with a peak at iron and a lower peak at gadolinium in the fully lit lanthanide row](docs/gallery/periodic-table-fe-gd.png)](docs/periodic-table.md)

In the fourth period, the coloured tiles rise towards iron (Fe) and fall away on either side. All 15 lanthanides, from La to Lu, form a second, lower peak at Gd. The colours and heights are illustrative. Recreate the full table with Blender EEVEE from the source directory.

```sh
python examples/table.py table.png
```

To draw the full table on a CPU, supply relative values for the elements of interest. This command also works with the wheel alone.

```sh
blemen periodic-table --values 'C=0.25,N=0.64,O=1' \
  --engine cycles --samples 8 --supersample 1 --tilt 26 -o elements.png
```

See [3D periodic tables](docs/periodic-table.md) for colours, camera controls and the Python API.

## Guides

- [BibTeX](CITATION.bib) and [CITATION.cff](CITATION.cff)
- [Installation](docs/installation.md) and [Python quickstart](docs/quickstart.md)
- [Commands](docs/subcommands.md) and [overlays](docs/overlays.md)
- [Sample inputs](examples/README.md) and [source package](src/blemen)

Run the CLI in a terminal or use a standalone Python script. Each render starts with an empty Blender scene.

## Contributions

Blemen is an independently maintained open-source project. External contributions, pull requests and issue submissions are currently closed. You are welcome to fork and adapt the software under GPLv3 or later.

## Citing Blemen

If you use Blemen in a paper, please cite the version you used. The BibTeX and CFF files give the author, title and version.

> K. Ishii, *Blemen*, version 0.1.0, Zenodo, [doi:10.5281/zenodo.25817806](https://doi.org/10.5281/zenodo.25817806).

For slides and posters, a short credit in the caption or acknowledgements is welcome.

> Rendered with Blemen (Kohei Ishii) and Blender.

Software citation is voluntary. Please cite the source of any third-party crystal structures separately. If you reuse an illustration from the gallery, follow the attribution terms below.

## Development

From the source directory, install an editable copy with the test and documentation dependencies.

```sh
python -m pip install -e ".[dev,docs]"
python -m pytest
python -m sphinx -W -b html docs docs/_build/html
```

## Licenses

- **Software** · The package, CLI, tests and example code use [GPLv3 or later](COPYING) (`GPL-3.0-or-later`).
- **Documentation and gallery** · The original text and gallery illustrations use [CC BY 4.0](licenses/CC-BY-4.0.txt). Credit Kohei Ishii, link to the source and license, and indicate any changes.
- **Your own renders** · You can publish figures made from your own data. Rendering alone does not apply either license to your output.

See [the notices and attribution example](NOTICE.md) for the scope of each license, third-party terms and sources of the atlas models.
