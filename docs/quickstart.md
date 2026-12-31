# First figure

After [installation](installation.md), keep the environment active. Pick a starting point below. Each command writes a PNG to the path after `-o`, relative to the directory where you run it.

- [I have a CIF file](#use-your-own-cif)
- [I want to try the sample crystals](#generate-sample-structures)
- [I have the wheel only and no CIF file](periodic-table.md#highlight-elements)
- [I want to use Python](#from-python)

## Use your own CIF

Change `structure.cif` to the path of your file. For a small preview, run

```sh
blemen render "structure.cif" --canvas-width 640 --samples 8 -o preview.png
```

Open `preview.png`. The default camera chooses a view that keeps the projected c axis vertical. If you see extra atoms along the edges, they are periodic copies. To hide those copies, add `--no-boundary`.

For a larger figure, increase the width and sample count. Keep a different output filename so you can compare the results.

```sh
blemen render "structure.cif" --canvas-width 1600 --samples 64 -o figure.png
```

The following sections use the supplied examples. For options you can apply directly to your own structure, see [Commands](subcommands.md#render) and [Overlays](overlays.md).

## Generate sample structures

From the folder containing `examples/`, run the generator once. Skip this step if you already created `demo/` while following the README.

```sh
python examples/make_inputs.py demo
```

This creates two idealized crystals locally. The generator stops if the directory already exists.

| Input | Structure | What to look for |
| --- | --- | --- |
| `demo/salt.cif` | Rock salt (NaCl) | Alternating sodium and chloride sites |
| `demo/fluoride.cif` | Cubic perovskite (KMgF₃) | A magnesium atom surrounded by six fluorine atoms |

### Draw rock salt

```sh
blemen render demo/salt.cif --samples 8 --canvas-width 640 --material glossy -o demo/salt.png
```

Open `demo/salt.png`. The larger violet spheres mark Na and the smaller green spheres mark Cl. To add a colour key, use `--legend right`. For a mixture of Na and K, follow [Mixed sites](overlays.md#mixed-sites).

### Reveal the centre of the perovskite

Large corner spheres can hide the central magnesium atom. Scale the display radii of K and Mg and choose a fixed view.

```sh
blemen render demo/fluoride.cif --view 110-tilt --samples 8 --canvas-width 640 \
  --radius-override 'K:0.40;Mg:0.64' --material glossy -o demo/fluoride.png
```

In `demo/fluoride.png`, the potassium spheres have 40% of their usual radius and the magnesium sphere has 64%. The atomic positions and the CIF file stay unchanged. Quote the whole list so the shell passes the semicolon to Blemen.

### Draw the MgF₆ octahedron

Keep the view and radii. Add bonds, translucent faces and colours that distinguish the three elements.

```sh
blemen render demo/fluoride.cif --view 110-tilt --samples 8 --canvas-width 640 \
  --radius-override 'K:0.40;Mg:0.64' --material glossy \
  --color-override 'K:0.022,0.155,0.43;Mg:0.88,0.31,0.018;F:0.015,0.57,0.36' \
  --bonds Mg-F:2.1 --polyhedra Mg-F:6 --polyhedra-opacity 0.19 \
  -o demo/octahedron.png
```

Compare `demo/octahedron.png` with `demo/fluoride.png`. The blue spheres mark K. The orange Mg atom sits inside an octahedron with a teal F atom at each vertex.

| Option | Meaning |
| --- | --- |
| `--bonds Mg-F:2.1` | Join Mg and F atoms within 2.1 Å of one another. |
| `--polyhedra Mg-F:6` | Use the six nearest fluorine neighbours as vertices. |
| `--polyhedra-opacity 0.19` | Make the faces transparent enough to see the central atom. |

## From Python

With either installation, save the following as `draw_salt.py` and run `python draw_salt.py`. ASE builds the cell in memory, so this example needs no CIF or source checkout.

```python
from pathlib import Path

from ase.build import bulk
from blemen import add_boundary_images, auto_rotation, render_blender

cell = bulk("NaCl", "rocksalt", a=5.64, cubic=True)
rotation, view = auto_rotation(cell)
render_blender(
    add_boundary_images(cell),
    Path("salt-python.png"),
    rotation,
    engine="cycles",
    samples=8,
    canvas_width=640,
    material="glossy",
)
print(view)
```

Open `salt-python.png`. If you already have an ASE `Atoms` object, use it as `cell`. Choose the view before adding periodic copies so that symmetry detection uses only the original sites. See the [Python API](api.md) for the remaining parameters.
