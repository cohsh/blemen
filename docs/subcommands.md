# Command reference

Run `blemen --help` to list the commands. For all options on one command, add `--help` after its name. The examples below use explicit output paths. Choose a new filename to keep an earlier render.

| Command | What to supply | What you get |
| --- | --- | --- |
| [render](#render) | One CIF file | A crystal structure with optional bonds, faces or labels |
| [periodic-table](#periodic-table) | Element symbols or values | A transparent PNG of the periodic table |
| [cage](#cage) | Optional shape, size and element symbols | A regular solid with a centre marker |

## render

The camera uses orthographic projection. The `--view` presets change the viewing direction. Mixed sites appear as coloured sectors.

Replace `input.cif` with your file. Use quotes around paths containing spaces.

```sh
blemen render input.cif --engine cycles --view auto --samples 8 --canvas-width 640 -o cell.png
```

Without `-o`, an input such as `demo/salt.cif` produces `demo/fig/salt.png`. If the input already lives in a directory named `fig`, the PNG goes beside it.

| Task | Option | Effect |
| --- | --- | --- |
| Change the view | `--view 001` | Look down the z axis. Some atoms can overlap in projection. |
| Set a rotation | `--rotation '28z,-68x'` | Rotate about z, then x. This overrides `--view`. |
| Match cell lengths | `--match-cell reference.cif` | Match the three edge lengths of the conventional reference cell for display. The input cell angles and fractional coordinates are preserved. |
| Show the primitive cell | `--primitive` | Request a primitive cell. The default requests a conventional cell. |
| Hide periodic copies | `--no-boundary` | Suppress copies on opposite faces, edges and corners. |
| Repeat the cell | `--repeat 2,2,1` | Double the cell along its first two lattice vectors. |
| Change the image width | `--canvas-width 1600` | Set the width in pixels before labels and legends are added. |
| Reduce noise | `--samples 64` | Increase sampling relative to an eight-sample Cycles preview. |
| Add reflections | `--material glossy` | Give the spheres a glossy finish. The default is matte. |

Matching cell lengths changes distances in the display. Use the original structures for measurements. The input files stay unchanged.

The automatic view keeps the projected c axis vertical. For examples using a single sample structure, see [First figure](quickstart.md) and [Overlays](overlays.md).

## periodic-table

No CIF is required. This example highlights carbon, nitrogen and oxygen on the full table.

```sh
blemen periodic-table --highlight C,N,O --engine cycles --samples 8 \
  --supersample 1 --tilt 26 -o highlighted.png
```

The default engine for this command is EEVEE. Use `--engine cycles` on a CPU-only machine. For relative heights, colours and camera angles, see [3D periodic tables](periodic-table.md).

## cage

Draw any of the five regular convex polyhedra without a structure file. The default is a tetrahedron with a 1 Å edge. Blue spheres mark the vertices and a grey sphere marks the centre. No elements are assigned by default.

```sh
blemen cage --canvas-width 480 -o tetrahedron.png
blemen cage --shape cube --canvas-width 480 -o cube.png
blemen cage --shape octahedron --canvas-width 480 -o octahedron.png
blemen cage --shape dodecahedron --canvas-width 480 -o dodecahedron.png
blemen cage --shape icosahedron --canvas-width 480 -o icosahedron.png
```

| `--shape` | Vertices | Edges | Faces |
| --- | ---: | ---: | ---: |
| `tetrahedron` | 4 | 6 | 4 triangles |
| `cube` | 8 | 12 | 6 squares |
| `octahedron` | 6 | 12 | 8 triangles |
| `dodecahedron` | 20 | 30 | 12 pentagons |
| `icosahedron` | 12 | 30 | 20 triangles |

Use `--edge` to set the distance between adjacent vertices in angstroms. The centre marker is separate from the vertices in the table. Set `--rotation` to override the view for a shape. Assign elements independently with `--element` for the vertices and `--center` for the centre.

In Python, use `build_cage` to inspect the coordinates or `render_cage` to draw the solid directly.

```python
from pathlib import Path
from blemen import build_cage, render_cage

solid = build_cage("cube", edge_length=2.0)
vertices, centre = solid.positions[:-1], solid.positions[-1]
render_cage(Path("cube-python.png"), shape="cube", edge_length=2.0, canvas_width=480)
```

To mark a position in an existing crystal, see [Site markers](overlays.md#site-markers).
