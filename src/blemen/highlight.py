"""Identify highlighted atoms by element and fractional coordinates."""
from __future__ import annotations

import numpy as np
from ase import Atoms
from .palette import parse_rgb as parse_highlight_color  # noqa: F401
from .cell import parse_sites as parse_highlight_spec


HIGHLIGHT_STYLES = ("color", "glow")


def resolve_highlighted_indices(atoms: Atoms, spec: str,
                                tol: float = 0.05) -> list[int]:
    """Return the indices of matching sites, including periodic copies.

    The tolerance is a distance in fractional coordinates. For a cubic cell
    with a 4 Å edge, the default tolerance of 0.05 corresponds to 0.2 Å."""
    parsed = parse_highlight_spec(spec)
    if not parsed:
        return []
    syms = atoms.get_chemical_symbols()
    sp = atoms.get_scaled_positions(wrap=False)
    out: set[int] = set()
    for sym_target, fx, fy, fz in parsed:
        target = np.array([fx, fy, fz])
        for i, s in enumerate(syms):
            if s != sym_target:
                continue
            diff = sp[i] - target
            diff -= np.round(diff)
            if np.linalg.norm(diff) < tol:
                out.add(i)
    return sorted(out)
