"""``blemen`` command-line entry point with subcommands."""
from __future__ import annotations

import argparse
from pathlib import Path

from ase import Atoms

from .cell import (
    read_structure,
    add_boundary_images,
    match_cell_to,
)
from .themes import THEMES, resolve_theme
from .bonds import detect_bonds
from .ghost import append_ghost_atoms, cage_bonds, parse_ghost_spec
from .forces import DEFAULT_FORCE_COLOR, parse_force_color
from .highlight import HIGHLIGHT_STYLES, parse_highlight_color
from .legend import append_element_legend
from .occupancy import resolve_occupancy_per_atom
from .palette import DEFAULT_PALETTE, PALETTES, parse_rgb
from .periodic_table import (
    DEFAULT_SIZE, DEFAULT_TILT, DEFAULT_AZIMUTH, DEFAULT_WINDOW,
    DEFAULT_SUPERSAMPLE, DEFAULT_SAMPLES, render_table,
)
from .views import VIEW_PRESETS, _resolve_view
from .tetrahedron import CAGE_VIEWS, render_cage as _render_cage


def _parse_repeat(spec: str) -> tuple[int, int, int]:
    parts = [int(x) for x in spec.split(",")]
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("--repeat expects 'NX,NY,NZ'")
    return tuple(parts)  # type: ignore[return-value]


def _element_overrides(spec, parse_value):
    """Read semicolon-separated element settings for either renderer."""
    out = {}
    for item in spec.split(";"):
        if not item.strip():
            continue
        symbol, raw = item.split(":", 1)
        symbol = symbol.strip()
        out[symbol] = parse_value(raw)
    return out


def _parse_color_override(spec: str) -> dict[str, tuple[float, float, float]]:
    return _element_overrides(spec, parse_rgb)


def _parse_radius_override(spec: str) -> dict[str, float]:
    return _element_overrides(spec, float)


def add_render_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("cif", type=Path, help="input CIF file")
    p.add_argument("-o", "--output", type=Path, default=None,
                   help="output PNG path (default: <cif-stem>.png in fig/)")
    p.add_argument("--rotation", default=None,
                   help="ASE rotation string, e.g. '28z,-68x'. Overrides --view.")
    p.add_argument("--view", default="auto",
                   choices=["auto", *VIEW_PRESETS.keys()],
                   help="Select an orthographic view unless --rotation is set.")
    p.add_argument("--primitive", action="store_true",
                   help="render the spglib primitive cell (default: conventional)")
    p.add_argument("--match-cell", type=Path, default=None,
                   help="Scale to match this reference CIF's lattice constants.")
    p.add_argument("--no-boundary", action="store_true",
                   help="do not duplicate atoms on cell faces/edges/corners")
    p.add_argument("--repeat", type=_parse_repeat, default=None,
                   help="replicate the cell, e.g. '2,2,2'")
    p.add_argument("--canvas-width", type=int, default=1200,
                   help="3D canvas width in px")
    p.add_argument("--material", default="matte",
                   choices=["matte", "glossy"],
                   help="Blender material style (default: matte).")
    p.add_argument("--palette", default=DEFAULT_PALETTE,
                   choices=PALETTES,
                   help="Element colour palette.")
    p.add_argument("--color-override", default=None, type=_parse_color_override,
                   help="Per-element colour overrides, e.g. 'Na:0.5,0.2,1;Cl:0.2,0.8,0.3'.")
    p.add_argument("--radius-override", default=None, type=_parse_radius_override,
                   help="Per-element radius scale overrides, e.g. 'Na:0.8;Cl:0.9'.")
    p.add_argument("--ghost", metavar="X,Y,Z",
                   help="Mark fractional positions, e.g. '0.25,0.25,0.25'. "
                        "Separate multiple positions with semicolons.")
    p.add_argument("--cage", nargs="?", const="any", metavar="ELEMENT",
                   help="Connect the nearest sites around the first marker. "
                        "Optionally limit the selection to one element.")
    p.add_argument("--cage-vertices", type=int, default=4,
                   help="Number of nearest sites to connect (default 4).")
    p.add_argument("--bonds", default=None,
                   help="Draw bonds for pairs such as S-F or C-F. Use S-F:1.9 for a 1.9 Å cutoff. The "
                        "default cutoff is 1.15 times the sum of the covalent radii.")
    p.add_argument("--polyhedra", default=None,
                   help="Draw coordination polyhedra. For example, S-F:6 selects six fluorine "
                        "neighbours per sulphur atom.")
    p.add_argument("--polyhedra-opacity", type=float, default=0.55,
                   help="Polyhedron opacity (0=invisible, 1=opaque).")
    p.add_argument("--occupancy", default=None,
                   help="Draw mixed sites as sectors. Use auto for CIF occupancies or specify "
                        "fractions by element, for example Na=Na:0.65,K:0.35.")
    p.add_argument("--highlight", default=None,
                   help="Highlight specific atoms by 'Symbol:fx,fy,fz[;...]' "
                        "(fractional coords). Boundary-image copies of the "
                        "same site are highlighted together.")
    p.add_argument("--highlight-color", default="1.0,0.5,0.0",
                   type=parse_highlight_color,
                   help="Highlight RGB triple (default '1.0,0.5,0.0' = orange).")
    p.add_argument("--highlight-style", default="glow", choices=HIGHLIGHT_STYLES)
    p.add_argument("--glow-strength", type=float, default=45.0,
                   help="Blender 'glow' highlight: rim emission strength "
                        "(default 45).")
    p.add_argument("--forces", default=None,
                   help="Draw force vectors from an (N, 3) NumPy file or use auto to request forces "
                        "from the attached ASE calculator.")
    p.add_argument("--force-scale", type=float, default=1.0,
                   help="Arrow length in Å per unit force (default 1.0).")
    p.add_argument("--force-color", default=DEFAULT_FORCE_COLOR,
                   type=parse_force_color,
                   help="Force-arrow RGB triple (default near-white).")
    p.add_argument("--force-shaft-radius", type=float, default=0.06,
                   help="Force-arrow shaft radius (default 0.06).")
    p.add_argument("--force-head-radius", type=float, default=0.15,
                   help="Force-arrow head radius (default 0.15).")
    p.add_argument("--force-forward", type=float, default=0.9,
                   help="Offset each arrow along its direction in units of the atom radius (default "
                        "0.9).")
    p.add_argument("--legend", default="none",
                   choices=["none", "right", "left", "bottom", "top"],
                   help="Append an element-colour legend.")
    p.add_argument("--legend-icon", type=int, default=64,
                   help="Legend icon (sphere) size in px.")
    p.add_argument("--labels", default="none", choices=["none", "element"],
                   help="Connect each element label in the margin to a representative atom.")
    p.add_argument("--background", default="white",
                   choices=tuple(THEMES),
                   help="Set the background and label colours (default white background).")
    p.add_argument("--engine", default="cycles", choices=["cycles", "eevee"],
                   help="Choose the Blender render engine (default cycles).")
    p.add_argument("--samples", type=int, default=128, help="Cycles samples per pixel.")
    p.add_argument("--symprec", type=float, default=1e-3, help="spglib tolerance")


def cmd_render(args: argparse.Namespace) -> None:
    atoms = read_structure(args.cif, primitive=args.primitive, standardize=True, symprec=args.symprec)
    preserve_info = dict(atoms.info)
    cell_kind = "primitive" if args.primitive else "conventional"

    if args.match_cell is not None:
        atoms = match_cell_to(atoms, args.match_cell, symprec=args.symprec)

    rotation, view_label = _resolve_view(atoms, args.rotation, args.view, args.symprec)

    if args.repeat is not None:
        atoms = atoms.repeat(args.repeat)

    if not args.no_boundary:
        atoms = add_boundary_images(atoms)

    n_ghost = 0
    if args.ghost:
        ghost_atoms = Atoms(cell=atoms.cell, pbc=atoms.pbc)
        append_ghost_atoms(ghost_atoms, parse_ghost_spec(args.ghost))
        if not args.no_boundary:
            ghost_atoms = add_boundary_images(ghost_atoms)
        n_ghost = len(ghost_atoms)
        atoms = atoms + ghost_atoms

    # Keep the CIF metadata available after transformations and ghost insertion.
    atoms.info.update(preserve_info)

    if args.output is None:
        fig_dir = (args.cif.parent / "fig"
                   if args.cif.parent.name != "fig" else args.cif.parent)
        fig_dir.mkdir(parents=True, exist_ok=True)
        out = fig_dir / (args.cif.stem + ".png")
    else:
        out = args.output
        out.parent.mkdir(parents=True, exist_ok=True)

    bonds: list[tuple[int, int]] = []
    if args.cage is not None:
        if not n_ghost:
            raise ValueError("--cage requires a marker position supplied with --ghost")
        target = None if args.cage == "any" else args.cage
        bonds.extend(cage_bonds(atoms, [len(atoms) - n_ghost], target,
                                n_vertices=args.cage_vertices, exclude_last=n_ghost))
    if args.bonds:
        bonds.extend(detect_bonds(atoms, args.bonds, exclude_last=n_ghost))

    from .blender_backend import render_blender
    from .highlight import resolve_highlighted_indices
    theme = resolve_theme(args.background)

    real = atoms[:-n_ghost] if n_ghost else atoms
    hi_idx = resolve_highlighted_indices(real, args.highlight) if args.highlight else None
    occupancies = resolve_occupancy_per_atom(real, args.occupancy)
    render_info = render_blender(
        atoms, out, rotation,
        canvas_width=args.canvas_width,
        palette=args.palette, n_ghost=n_ghost,
        color_override=args.color_override,
        radius_override=args.radius_override,
        bg_color=theme["bg"], engine=args.engine, samples=args.samples,
        highlight_indices=hi_idx,
        highlight_color=args.highlight_color,
        highlight_style=args.highlight_style,
        glow_strength=args.glow_strength,
        material=args.material,
        occupancies=occupancies, bonds=bonds,
        forces=args.forces,
        force_scale=args.force_scale,
        force_color=args.force_color,
        force_shaft_radius=args.force_shaft_radius,
        force_head_radius=args.force_head_radius,
        force_forward=args.force_forward,
        polyhedra_spec=args.polyhedra,
        polyhedra_opacity=args.polyhedra_opacity,
    )
    if args.labels != "none" and render_info is not None:
        from .site_labels import append_site_labels
        margin_bg = tuple(int(round(255 * c)) for c in theme["bg"])
        append_site_labels(out, render_info, palette=args.palette,
                           color_override=args.color_override,
                           text_color=theme["fg"], bg=margin_bg)

    if args.legend != "none":
        extra_symbols = sorted({sym for parts in occupancies.values() for sym, _ in parts})
        append_element_legend(out, real, args.palette,
                              position=args.legend, icon_px=args.legend_icon,
                              color_override=args.color_override,
                              extra_symbols=extra_symbols or None,
                              material=args.material, engine=args.engine, samples=args.samples)

    print(f"wrote {out} ({len(atoms)} atoms in {cell_kind} cell, "
          f"view={view_label}, rot='{rotation}')")


def _render_options(args):
    """Keep command dispatch and the output path out of renderer keywords."""
    return {k: v for k, v in vars(args).items() if k not in {"cmd", "func", "output"}}


def cmd_cage(args: argparse.Namespace) -> None:
    _render_cage(args.output, **_render_options(args))
    print(f"wrote {args.output}")


def _tile_values(spec: str) -> dict[str, float]:
    values = {}
    for item in spec.split(","):
        symbol, raw = item.split("=")
        symbol = symbol.strip()
        if symbol in values:
            raise argparse.ArgumentTypeError(f"Duplicate value for {symbol}")
        values[symbol] = float(raw)
    return values


def _table_size(spec: str) -> tuple[int, int]:
    width, height = spec.lower().split("x")
    return int(width), int(height)


def cmd_periodic_table(args: argparse.Namespace) -> None:
    options = _render_options(args)
    overrides = options.pop("color_override", None)
    if overrides:
        options["color"] = overrides
    render_table(args.output, **options)
    print(f"wrote {args.output}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="blemen",
        description="Render crystal structures, regular polyhedra and 3D periodic tables in Blender.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_render = sub.add_parser("render",
                              help="Render a crystal structure from a CIF file to PNG.")
    add_render_args(p_render)
    p_render.set_defaults(func=cmd_render)

    table = sub.add_parser("periodic-table", help="Render a 3D periodic table of raised tiles.")
    table.add_argument("-o", "--output", type=Path, default=Path("fig/periodic-table.png"))
    table.add_argument("--values", type=_tile_values, metavar="C=0.25,N=0.64,O=1",
                       help="Activate tiles and set relative values from 0 to 1.")
    table.add_argument("--highlight", type=lambda text: [s.strip() for s in text.split(",")],
                       help="Activate extra tiles at full height, e.g. C,N,O.")
    colors = table.add_mutually_exclusive_group()
    colors.add_argument("--color", type=parse_rgb, help="Uniform active colour as r,g,b.")
    colors.add_argument("--color-override", type=_parse_color_override,
                        help="Individual active colours, e.g. 'C:1,0.4,0.1;O:0.1,0.6,1'.")
    table.add_argument("--window", choices=("full", "auto"), default=DEFAULT_WINDOW,
                       help="Full table or a close-up around the active tiles.")
    table.add_argument("--pad", type=int, default=1, help="Margin in grid positions for auto.")
    table.add_argument("--size", type=_table_size, default=DEFAULT_SIZE, metavar="WxH")
    table.add_argument("--tilt", dest="tilt_deg", type=float, default=DEFAULT_TILT)
    table.add_argument("--az", dest="az_deg", type=float, default=DEFAULT_AZIMUTH)
    table.add_argument("--font", dest="label_font", type=Path, help="Local font for the symbols.")
    table.add_argument("--supersample", type=int, default=DEFAULT_SUPERSAMPLE)
    table.add_argument("--engine", choices=("cycles", "eevee"), default="eevee")
    table.add_argument("--samples", type=int, default=DEFAULT_SAMPLES)
    table.set_defaults(func=cmd_periodic_table)

    cage = sub.add_parser("cage", argument_default=argparse.SUPPRESS,
                          help="Render a regular polyhedron.")
    cage.add_argument("--shape", choices=tuple(CAGE_VIEWS),
                       help="Regular solid to draw (default: tetrahedron).")
    cage.add_argument("-o", "--output", type=Path, default=Path("fig/cage.png"))
    cage.add_argument("--element", dest="vertex_element",
                      help="Use an element at the vertices instead of geometric markers.")
    cage.add_argument("--edge", dest="edge_length", type=float, help="Edge length in Å.")
    cage.add_argument("--rotation")
    cage.add_argument("--canvas-width", type=int)
    cage.add_argument("--bondlinewidth", type=float, help="Edge radius in Å.")
    cage.add_argument("--palette", choices=PALETTES)
    cage.add_argument("--center", dest="center_element", help="Element at the centre.")
    cage.set_defaults(func=cmd_cage)

    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
