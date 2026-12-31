"""Display markers at fractional positions and edges between nearby sites."""
from __future__ import annotations

import numpy as np
from ase import Atoms
from ase.data import atomic_numbers, chemical_symbols

from .cell import parse_sites
from .polyhedra import outline_edges

MARKER_SYMBOL = chemical_symbols[0]
GHOST_COLOR: tuple[float, float, float] = (0.46, 0.50, 0.55)
GHOST_RADIUS_SCALE: float = 1.05


def parse_ghost_spec(spec: str) -> list[tuple[int, float, float, float]]:
    """Read fractional positions. An optional symbol supplies a display radius."""
    sites = parse_sites(spec, default_symbol=MARKER_SYMBOL)
    try:
        return [(atomic_numbers[symbol], x, y, z) for symbol, x, y, z in sites]
    except KeyError as exc:
        raise ValueError(f"Unknown element symbol {exc.args[0]}") from exc


def append_ghost_atoms(atoms: Atoms, ghosts: list[tuple[int, float, float, float]]) -> int:
    """Append ghost atoms in-place. Returns the number of ghosts appended."""
    if not ghosts:
        return 0
    cell = atoms.cell
    cart = np.array([[fx, fy, fz] for _, fx, fy, fz in ghosts]) @ cell.array
    nums = [Z for Z, *_ in ghosts]
    extra = Atoms(numbers=nums, positions=cart, cell=cell, pbc=atoms.pbc)
    atoms += extra
    return len(ghosts)


def cage_bonds(atoms: Atoms, center_indices, target_symbol: str | None = None,
               n_vertices: int = 4, *, exclude_last: int = 0) -> list[tuple[int, int]]:
    """Connect the nearest vertices, optionally restricting them to one element.

    Distances are Cartesian. Skip centres and trailing display markers.
    Draw no edges if too few vertices are available.
    """
    if n_vertices < 2 or not 0 <= exclude_last <= len(atoms):
        raise ValueError("Invalid vertex count or number of excluded sites")
    indices = range(len(atoms))
    centres = {indices[index] for index in center_indices}
    symbols = atoms.get_chemical_symbols()
    candidates = [i for i in range(len(atoms) - exclude_last)
                  if i not in centres and (target_symbol is None or symbols[i] == target_symbol)]
    if len(candidates) < n_vertices:
        return []
    edges: set[tuple[int, int]] = set()
    for ci in centres:
        distances = np.linalg.norm(atoms.positions[candidates] - atoms.positions[ci], axis=1)
        nearest = np.argsort(distances, kind="stable")[:n_vertices]
        vertices = sorted(candidates[i] for i in nearest)
        for a, b in outline_edges(atoms.positions[vertices]):
            edges.add((vertices[a], vertices[b]))
    return sorted(edges)
