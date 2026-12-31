"""Draw regular polyhedra with optional elements at the vertices and centre."""
from __future__ import annotations

from itertools import product
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.data import atomic_numbers

from .blender_backend import render_blender
from .ghost import MARKER_SYMBOL, cage_bonds
from .palette import DEFAULT_PALETTE, slide_radii
from .views import VIEW_PRESETS

DEFAULT_VERTEX = MARKER_SYMBOL
DEFAULT_EDGE = 1.0
DEFAULT_SHAPE = "tetrahedron"
CAGE_VIEWS = {
    "tetrahedron": "29x",
    "cube": VIEW_PRESETS["ortho"],
    "octahedron": VIEW_PRESETS["111"],
    "dodecahedron": "-58x",
    "icosahedron": VIEW_PRESETS["111"],
}


def _vertices(shape: str) -> np.ndarray:
    """Generate centred vertices using sign changes and cyclic permutations."""
    signs = (1, -1)
    cube = np.array(list(product(signs, repeat=3)), dtype=float)
    if shape == "tetrahedron":
        return cube[cube.prod(axis=1) > 0]
    if shape == "cube":
        return cube
    if shape == "octahedron":
        return np.vstack((np.eye(3), -np.eye(3)))
    if shape not in ("icosahedron", "dodecahedron"):
        raise ValueError(f"Unknown cage shape {shape!r}")

    phi = (1 + np.sqrt(5)) / 2
    short = 1 / phi if shape == "dodecahedron" else 1
    rectangle = np.array([(0, x * short, y * phi) for x, y in product(signs, repeat=2)])
    points = np.vstack([np.roll(rectangle, i, axis=1) for i in range(3)])
    return np.vstack((cube, points)) if shape == "dodecahedron" else points


def build_cage(shape: str = DEFAULT_SHAPE, *, edge_length: float = DEFAULT_EDGE,
               vertex_Z: int = atomic_numbers[DEFAULT_VERTEX], center_Z: int = 0) -> Atoms:
    """Return a regular solid with its centre last. Zero denotes a geometric marker."""
    if not np.isfinite(edge_length) or edge_length <= 0:
        raise ValueError("Use a finite, positive edge length")
    vertices = _vertices(shape)
    # All vertices are symmetry equivalent, so one nearest-neighbour distance suffices.
    unit = np.linalg.norm(vertices[1:] - vertices[0], axis=1).min()
    positions = np.vstack((vertices * (edge_length / unit), np.zeros(3)))
    return Atoms(numbers=[vertex_Z] * len(vertices) + [center_Z], positions=positions)


def build_tetrahedron(vertex_Z: int = atomic_numbers[DEFAULT_VERTEX],
                      edge_length: float = DEFAULT_EDGE, center_Z: int = 0) -> Atoms:
    """Build a regular tetrahedron with four equivalent vertices and a central site."""
    return build_cage("tetrahedron", vertex_Z=vertex_Z, edge_length=edge_length, center_Z=center_Z)


def render_cage(out: Path, *, shape: str = DEFAULT_SHAPE,
                vertex_element: str = DEFAULT_VERTEX,
                edge_length: float = DEFAULT_EDGE,
                rotation: str | None = None,
                canvas_width: int = 1600,
                palette: str = DEFAULT_PALETTE,
                bondlinewidth: float | None = None,
                center_element: str | None = None,
                transparent_background: bool = False) -> None:
    """Draw a regular solid. The default is a unit tetrahedron without assigned elements.

    Assign vertex and centre elements independently. The size of geometric
    markers scales with the edge length. Elements use their usual display radii.
    """
    if bondlinewidth is not None and (not np.isfinite(bondlinewidth) or bondlinewidth <= 0):
        raise ValueError("Use a finite, positive edge radius")
    try:
        vertex = atomic_numbers[vertex_element]
        center = 0 if center_element is None else atomic_numbers[center_element]
    except KeyError as exc:
        raise ValueError(f"Unknown element symbol {exc.args[0]}") from exc
    atoms = build_cage(shape, vertex_Z=vertex, edge_length=edge_length, center_Z=center)
    count = len(atoms) - 1
    edges = cage_bonds(atoms, [count], n_vertices=count)
    if rotation is None:
        rotation = CAGE_VIEWS[shape]
    scale = edge_length * 0.095 / slide_radii(np.array([0]))[0]
    render_blender(
        atoms, out, rotation, canvas_width=canvas_width, palette=palette,
        n_ghost=int(center == 0), frame_edges=[], transparent_bg=transparent_background,
        color_override={MARKER_SYMBOL: (0.12, 0.32, 0.55)},
        radius_override={MARKER_SYMBOL: scale},
        bonds=edges, bond_radius=0.024 * edge_length if bondlinewidth is None else bondlinewidth,
    )
