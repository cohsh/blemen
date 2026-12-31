# 3D periodic tables

Blemen builds each tile and its element symbol as 3D geometry in Blender. Inactive tiles are graphite grey. Active tiles emit light, and their height can vary with a value. The output is a transparent PNG.

![A level periodic table with a peak at Fe and all 15 lanthanides highlighted from La to Lu](gallery/periodic-table-fe-gd.png)

The example uses illustrative heights and colours. Fe has the largest value. All 15 lanthanides are highlighted, with a lower peak at Gd. The camera looks straight across the rows with a 26-degree tilt. Run `python examples/table.py table.png` from the source directory to reproduce the figure with EEVEE.

## Highlight elements

```sh
blemen periodic-table --highlight C,N,O --engine cycles --samples 8 \
  --tilt 26 --supersample 1 -o selected.png
```

Open `selected.png` in your current folder. The three gold tiles mark carbon, nitrogen and oxygen. This example runs on a CPU. The remaining examples use EEVEE by default.

The table contains 118 elements. La through Lu and Ac through Lr occupy separate rows. With no selection, all tiles stay at the base height.

## Show relative values

```sh
blemen periodic-table -o heights.png --values 'C=0.25,N=0.64,O=1' \
  --tilt 26 --size 1200x650
```

Each value activates its tile. Blemen clips finite values to the interval from zero to one. The rise above the base is proportional to the square root of the clipped value. In this example, the tiles rise to 50%, 80% and 100% of the maximum rise. The values control the display and do not represent a composition. A supplied zero lights the tile at base height. Omitted elements remain dark unless selected with `--highlight`. An explicit value takes precedence over a highlight.

The default view includes the whole table. For an optional close-up, `--window auto` shows the active elements with `--pad` rows and columns of neighbours.

## Choose colours

```sh
blemen periodic-table -o colours.png --highlight C,N,O --az 0 \
  --color-override 'C:1,0.38,0.09;N:0.17,0.82,0.65;O:0.12,0.42,1'
```

Use `--color 0.2,0.5,0.9` for a uniform colour or `--color-override` for individual colours. Specify linear RGB components from zero to one. The default active colour is warm gold. Colour overrides alone do not activate tiles.

## Camera and output

| Option | Effect |
| --- | --- |
| `--az 0` | Keep rows horizontal and columns vertical. This is the default. |
| `--tilt 26` | Show the sides of the raised tiles. The default is 38 degrees. Use zero for a view from above. |
| `--size 1100x620` | Final width and height in pixels. |
| `--supersample 2` | Render at twice the width and height, then reduce to the requested size. Use 1 to skip the reduction. |
| `--font` | Supply a local TTF or OTF file for the symbols. Otherwise Blender uses its built-in font. |
| `--engine eevee` | EEVEE is the default and needs a compatible graphics context. Use `--engine cycles` for CPU rendering. |
| `--samples 48` | Samples per pixel before the final size reduction. |

For a completely straight overhead view, use both `--az 0` and `--tilt 0`. A shallow tilt reveals the heights while keeping the symbols easy to read.

## From Python

```python
from blemen import render_table

render_table(
    "elements-python.png",
    values={"C": 0.25, "N": 0.64, "O": 1.0},
    color={"C": (0.05, 0.45, 0.70)},
    az_deg=0,
    tilt_deg=26,
)
```

Use `blemen.build_cells` to inspect the selection and normalised values without starting Blender. The grid coordinates are available as `blemen.PT_LAYOUT`.
