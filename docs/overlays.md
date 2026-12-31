# Overlays

The following options apply to `blemen render`. Use the [sample structures](quickstart.md#generate-sample-structures) or supply your own CIF. Quote lists containing semicolons so the shell passes the entire list to Blemen.

| Option | Effect |
| --- | --- |
| `--bonds Mg-F:2.1` | Draw cylinders connecting Mg and F within 2.1 angstroms. |
| `--polyhedra Mg-F:6` | Draw the convex hull of six neighbouring fluorine sites around each Mg. |
| `--polyhedra-opacity 0.3` | Set the opacity of each face. |
| `--occupancy 'K=K:0.7,Rb:0.3'` | Colour sectors of each K sphere by the supplied fractions. |
| `--palette slide` | Use presentation colours. The default `jmol` palette is read from ASE. |
| `--color-override 'K:0.1,0.4,0.8'` | Set an RGB triple for a species. |
| `--radius-override 'K:0.6'` | Scale its display radius. |
| `--highlight 'Mg:0.5,0.5,0.5'` | Mark a site using fractional coordinates. |
| `--forces forces.npy` | Draw per-atom vector arrows in the crystal frame. |
| `--labels element` | Add element names with leader lines. |
| `--legend right` | Place an element legend next to the image. |

## Bonds and polyhedra

In `Mg-F:2.1`, the last number is a **distance** in angstroms. In `Mg-F:6`, the last number is a **count** of fluorine neighbours. See the [octahedron example](quickstart.md#reveal-the-centre-of-the-perovskite) to use both options together.

## Site markers

Use `--ghost` to mark a fractional position in the displayed cell. The following example places a marker between the atoms in the [rock salt sample](quickstart.md#generate-sample-structures).

```sh
blemen render demo/salt.cif --ghost 0.25,0.25,0.25 --view 001 \
  --radius-override X:2 --samples 8 --canvas-width 480 -o demo/marker.png
```

The grey marker appears near the lower left. `X` denotes an unassigned site, so `--radius-override X:2` doubles its display radius. Separate multiple positions with semicolons and quote the list. An optional `Symbol:` prefix uses that element's radius. Markers do not change the input structure or appear in the element legend.

Add `--cage` to connect the four nearest displayed atoms around the first marker. Use `--cage ELEMENT` to consider only one element and `--cage-vertices` to change the count. Distances refer to the displayed atoms, including any boundary copies.

## Mixed sites

Use the generated rock salt cell to illustrate a 65/35 mixture on the sodium sublattice.

```sh
blemen render demo/salt.cif --samples 16 --material glossy \
  --occupancy 'Na=Na:0.65,K:0.35' -o demo/mixed.png
```

Every displayed Na site has the same two sectors. They represent average occupancy. The input file remains unchanged. Compare the [mixed-site atlas](atlas.md#mixed-sites) for more examples.

For CIF input, `--occupancy auto` uses the occupancy information that ASE reads. Verify the mapping if the same element occupies inequivalent sites. Cell standardization and boundary images can change site indices, and matching by element alone can be ambiguous. When every site of an element has the same composition, use an explicit assignment as above. Check that fractions sum to one.


## Force arrows

Supply a NumPy array with three components per row. Match the rows to the atom order of the cell being rendered. Standardisation, repetition and boundary copies can change that order. Use `--no-boundary` if the array describes the standardised cell without extra copies. For direct control over the atom order, pass the matching `Atoms` object and force array to `render_blender` in Python.
