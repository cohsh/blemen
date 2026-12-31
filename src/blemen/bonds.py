"""Detect selected element pairs for Blender cylinders."""
from __future__ import annotations

import numpy as np
from ase import Atoms
from ase.data import atomic_numbers, covalent_radii


DEFAULT_TOLERANCE: float = 1.15


def parse_bond_spec(spec: str) -> list[tuple[str, str, float | None]]:
    """Parse element pairs and optional distance cutoffs in angstroms.

    For example, ``S-F;C-F:1.9`` selects the default cutoff for S–F bonds
    and a cutoff of 1.9 Å for C–F bonds."""
    out: list[tuple[str, str, float | None]] = []
    for item in spec.split(";"):
        item = item.strip()
        if not item:
            continue
        if ":" in item:
            pair, cutoff_s = item.split(":", 1)
            cutoff: float | None = float(cutoff_s)
        else:
            pair, cutoff = item, None
        a, b = pair.split("-")
        out.append((a.strip(), b.strip(), cutoff))
    return out


def _pair_cutoff(a: str, b: str, override: float | None,
                 tolerance: float) -> float:
    if override is not None:
        return override
    return (covalent_radii[atomic_numbers[a]]
            + covalent_radii[atomic_numbers[b]]) * tolerance


def detect_bonds(atoms: Atoms, spec: str,
                 tolerance: float = DEFAULT_TOLERANCE,
                 exclude_last: int = 0) -> list[tuple[int, int]]:
    """Return deduplicated bond pairs (i, j) with i < j for every A–B pair
    whose Cartesian distance is below the cutoff.

    ``exclude_last`` skips the trailing N atoms (ghost atoms appended after
    the real structure) from being considered as bond endpoints."""
    pairs = parse_bond_spec(spec)
    if not pairs:
        return []
    syms = atoms.get_chemical_symbols()
    n = len(atoms) - exclude_last
    pos = atoms.positions[:n]
    syms = syms[:n]
    out: set[tuple[int, int]] = set()
    for a_sym, b_sym, override in pairs:
        cutoff = _pair_cutoff(a_sym, b_sym, override, tolerance)
        a_idx = [i for i, s in enumerate(syms) if s == a_sym]
        b_idx = [i for i, s in enumerate(syms) if s == b_sym]
        if not a_idx or not b_idx:
            continue
        for i in a_idx:
            d = np.linalg.norm(pos[b_idx] - pos[i], axis=1)
            for k, dist in enumerate(d):
                j = b_idx[k]
                if i == j or dist > cutoff or dist < 1e-6:
                    continue
                out.add((min(i, j), max(i, j)))
    return sorted(out)
