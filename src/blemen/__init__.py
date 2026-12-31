"""Render crystal structures, regular polyhedra and periodic tables with Blender."""
from __future__ import annotations

from .palette import (
    DEFAULT_PALETTE, PALETTES,
    SLIDE_OVERRIDES,
    palette_colors,
    slide_radii,
)
from .views import VIEW_PRESETS, auto_rotation, crystal_system_from_spglib
from .cell import (
    reduce_to_primitive,
    standardize_conventional,
    add_boundary_images,
    match_cell_to,
)
from .ghost import (
    parse_ghost_spec,
    append_ghost_atoms,
    cage_bonds,
    GHOST_COLOR,
    GHOST_RADIUS_SCALE,
)
from .bonds import detect_bonds, parse_bond_spec
from .forces import parse_force_color, resolve_forces
from .highlight import (
    HIGHLIGHT_STYLES,
    parse_highlight_color,
    parse_highlight_spec,
    resolve_highlighted_indices,
)
from .polyhedra import build_polyhedra, parse_polyhedra_spec
from .occupancy import (
    occupancy_from_atoms_info,
    parse_occupancy_spec,
    resolve_occupancy_per_atom,
)
from .legend import append_element_legend
from .periodic_table import PT_LAYOUT, build_cells, render_table
from .site_labels import append_site_labels
from .blender_backend import render_blender
from .tetrahedron import build_cage, render_cage

__version__ = "0.1.0"
__all__ = [
    "DEFAULT_PALETTE", "PALETTES", "SLIDE_OVERRIDES",
    "palette_colors", "slide_radii",
    "VIEW_PRESETS", "auto_rotation", "crystal_system_from_spglib",
    "reduce_to_primitive", "standardize_conventional",
    "add_boundary_images", "match_cell_to",
    "parse_ghost_spec", "append_ghost_atoms", "cage_bonds",
    "GHOST_COLOR", "GHOST_RADIUS_SCALE",
    "detect_bonds", "parse_bond_spec",
    "parse_force_color", "resolve_forces",
    "HIGHLIGHT_STYLES", "parse_highlight_color",
    "parse_highlight_spec", "resolve_highlighted_indices",
    "build_polyhedra", "parse_polyhedra_spec",
    "occupancy_from_atoms_info", "parse_occupancy_spec",
    "resolve_occupancy_per_atom",
    "append_element_legend",
    "append_site_labels",
    "build_cage", "render_cage",
    "render_blender", "PT_LAYOUT", "build_cells", "render_table",
]
