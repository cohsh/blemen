# Crystal gallery

These six Blender renders use idealized cells generated with ASE. For a broader comparison, explore the [100 structure types in the crystal atlas](atlas.md). A sphere at a cell boundary can appear more than once. The display radii, colours and highlights are illustrative and carry no calculated property values.

## One octahedron, two engines

The orange magnesium atom has six teal fluorine neighbours. The blue corner spheres are periodic images of potassium. The two views use the same cell, rotation, camera bounds, materials and lighting. Compare the reflections on potassium and the transparent faces of the MgF₆ octahedron.

::::{container} crystal-grid

:::{figure} gallery/fluoride-cycles.png
:alt: Potassium magnesium fluoride with blue corner sites surrounding an orange octahedron with teal vertices.

**Cycles** · 16 samples per pixel
:::

:::{figure} gallery/fluoride-eevee.png
:alt: The same potassium magnesium fluoride structure under EEVEE with sharper reflections on the corner atoms.

**EEVEE** · Same camera and geometry
:::

::::

## Bond networks

::::{container} crystal-grid

:::{figure} gallery/salt.png
:alt: Cubic network of alternating teal sodium and silver chloride sites on a dark background.

**Rock salt** · Teal sodium and silver chloride sites. Each Na–Cl bond changes colour at its midpoint.
:::

:::{figure} gallery/diamond.png
:alt: Blue carbon atoms joined in a tetrahedral diamond network, with thin lines outlining the cubic cell.

**Diamond** · Carbon neighbours within 1.6 Å are joined by thick cylinders. Thin lines mark the cell.
:::

::::

## Encoding a site

::::{container} crystal-grid

:::{figure} gallery/occupancy.png
:alt: Mixed sodium and potassium sites drawn as blue and orange sectors with pale green chloride sites.

**Fractional occupancy** · Blue and orange sectors encode Na 0.65 and K 0.35 on each cation site. The example shows fractions, not a particular arrangement of atoms.
:::

:::{figure} gallery/layers.png
:alt: A tilted graphene sheet with a gold halo around a single carbon atom.

**Graphene** · The halo identifies one selected carbon in a finite view of a sheet. Bonds outside the view are omitted.
:::

::::

## Reproduce a figure

Run these commands from the source directory after [installation](installation.md). The first pair needs a graphics environment that supports EEVEE. On a CPU-only host, choose a Cycles case.

```sh
python examples/gallery.py figures --case fluoride-cycles
python examples/gallery.py figures --case fluoride-eevee
```

| Case | Principal setting |
| --- | --- |
| `fluoride-cycles`, `fluoride-eevee` | Mg–F cutoff 2.1 Å and face opacity 0.19 |
| `salt` | Na–Cl cutoff 2.9 Å and a dark background |
| `diamond` | Cubic cell, 3.57 Å lattice parameter |
| `occupancy` | `Na=Na:0.65,K:0.35` |
| `layers` | Four by four graphene cells with a selected site |

Omit `--case` to render the set in order. Output is 840 × 700 pixels by default. Use `--width` to change the size and `--samples` for Cycles. Write into a separate directory to keep the reference images intact. Different graphics drivers and Blender releases can affect shading.
