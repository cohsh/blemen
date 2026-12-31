"""Geometry and styling for Blender scenes."""
from __future__ import annotations

from itertools import product

import numpy as np
from ase.io.utils import rotate as rotation_matrix  # noqa: F401

from .ghost import GHOST_COLOR, GHOST_RADIUS_SCALE
from .palette import palette_colors, slide_radii


def atom_style(atoms, palette, color_override, radius_override, n_ghost):
    if not 0 <= n_ghost <= len(atoms):
        raise ValueError("Invalid number of ghost sites")
    colors = palette_colors(atoms.numbers, palette, color_override)
    radii = slide_radii(atoms.numbers)
    if radius_override:
        for i, symbol in enumerate(atoms.get_chemical_symbols()):
            if symbol in radius_override:
                radii[i] *= radius_override[symbol]
    if n_ghost:
        colors[-n_ghost:] = GHOST_COLOR
        radii[-n_ghost:] *= GHOST_RADIUS_SCALE
    return colors, radii


def cell_corners(cell):
    return np.array(list(product((0, 1), repeat=3))) @ np.asarray(cell)


def cell_edges(cell, grid=(1, 1, 1)):
    """Return pairs of endpoints for the grid lines along each cell axis."""
    shape = tuple(int(n) for n in grid)
    if len(shape) != 3 or min(shape) <= 0:
        raise ValueError("Expected three positive grid dimensions")
    steps = np.asarray(cell) / np.array(shape)[:, None]
    edges = []
    for axis in range(3):
        ranges = [range(1 if i == axis else n + 1) for i, n in enumerate(shape)]
        for indices in product(*ranges):
            start = np.asarray(indices) @ steps
            edges.append((start, start + cell[axis]))
    return edges


def frame_bounds(points, radius):
    lo = points[:, :2].min(axis=0) - 1.1 * radius
    hi = points[:, :2].max(axis=0) + 1.1 * radius
    return (*lo, *hi)


def camera_frame(points, radii, canvas_width, bbox=None):
    bounds = frame_bounds(points, radii.max()) if bbox is None else bbox
    xlo, ylo, xhi, yhi = bounds
    width, height = xhi - xlo, yhi - ylo
    if width <= 0 or height <= 0 or canvas_width <= 0:
        raise ValueError("Camera dimensions must be positive")
    return (bounds, (xlo + xhi) / 2, (ylo + yhi) / 2, max(width, height),
            float(points[:, 2].max()), max(1, round(canvas_width * height / width)))
