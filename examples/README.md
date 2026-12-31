# Example structures

After [installing Blemen](../docs/installation.md), open a terminal in the folder containing `pyproject.toml` and `examples/`. Run `python examples/make_inputs.py demo` once. The script creates a new folder and refuses to overwrite an existing one. It constructs ideal cells with ASE and downloads no data.

| File | Model | Suggested use |
| --- | --- | --- |
| `salt.cif` | Cubic rock salt, 5.64 angstrom cell | Colour and radius overrides |
| `fluoride.cif` | Ideal cubic potassium magnesium fluoride, 4 angstrom cell | Cell replicas and octahedral coordination |

The parameters are illustrative. These models are unsuitable as reference data for a materials calculation. Follow the [first figure](../README.md#first-figure) or the [Python example](../docs/quickstart.md#from-python).

## 3D periodic table

Run `python examples/table.py table.png` with EEVEE to recreate the [3D periodic table](../docs/periodic-table.md). The highest tile is Fe. The row from La to Lu repeats the colours above it and peaks at Gd. Edit the relative values and linear RGB colours in `TILES` to explore other patterns.

## Gallery renders

Run `python examples/gallery.py figures` in a Blender-capable Python environment. This creates six PNG files directly from synthetic ASE structures. A single scene can be selected with `--case`. The available names are `fluoride-cycles`, `fluoride-eevee`, `salt`, `diamond`, `occupancy` and `layers`. Use an output directory separate from the checked-in images.
