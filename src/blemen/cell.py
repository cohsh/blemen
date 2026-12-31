"""Cell-level transforms: spglib standardisation, primitive reduction,
boundary atom replication, and matched-cell scaling for side-by-side figures."""
from __future__ import annotations

from itertools import product
from pathlib import Path

import numpy as np
import spglib
from ase import Atoms
from ase.io import read


def read_structure(path: Path, *, primitive=False, standardize=False, symprec=1e-3):
    """Load an ASE structure while preserving CIF metadata across cell transforms."""
    options = {"fractional_occupancies": True} if Path(path).suffix.lower() == ".cif" else {}
    atoms = read(path, **options)
    info = dict(atoms.info)
    if primitive:
        atoms = reduce_to_primitive(atoms, symprec=symprec)
    elif standardize:
        atoms = standardize_conventional(atoms, symprec=symprec)
    atoms.info.update(info)
    return atoms


def _cell_tuple(atoms: Atoms):
    return (
        np.asarray(atoms.cell.array),
        np.asarray(atoms.get_scaled_positions()),
        np.asarray(atoms.numbers),
    )


def _converted_cell(atoms: Atoms, result) -> Atoms:
    if result is None:
        return atoms
    lat, pos, nums = result
    return Atoms(numbers=nums, scaled_positions=pos, cell=lat, pbc=True)


def reduce_to_primitive(atoms: Atoms, symprec: float = 1e-3) -> Atoms:
    result = spglib.find_primitive(_cell_tuple(atoms), symprec=symprec)
    return _converted_cell(atoms, result)


def standardize_conventional(atoms: Atoms, symprec: float = 1e-3) -> Atoms:
    result = spglib.standardize_cell(_cell_tuple(atoms), to_primitive=False, symprec=symprec)
    return _converted_cell(atoms, result)


def add_boundary_images(atoms: Atoms, tol: float = 1e-3) -> Atoms:
    """Return a cell with periodic copies of atoms on its faces, edges and corners.

    The tolerance ``tol`` is given in fractional coordinates."""
    sp = atoms.get_scaled_positions(wrap=True)
    new_pos: list[list[float]] = []
    parents: list[int] = []
    for i, s in enumerate(sp):
        per_axis: list[list[int]] = []
        for ax in range(3):
            offs = [0]
            if s[ax] < tol:
                offs.append(1)
            elif s[ax] > 1 - tol:
                offs.append(-1)
            per_axis.append(offs)
        for dx, dy, dz in product(*per_axis):
            new_pos.append([s[0] + dx, s[1] + dy, s[2] + dz])
            parents.append(i)
    images = atoms[parents]
    images.set_scaled_positions(np.asarray(new_pos).reshape(-1, 3))
    return images


def match_cell_to(atoms: Atoms, ref_cif: Path, symprec: float = 1e-3) -> Atoms:
    """Return a copy with the edge lengths of the conventional cell in ``ref_cif``.

    The cell angles and fractional coordinates of ``atoms`` are preserved."""
    ref = standardize_conventional(read(ref_cif), symprec=symprec)
    ref_par = ref.cell.cellpar()
    cur_par = atoms.cell.cellpar()
    scale = np.array([ref_par[i] / cur_par[i] for i in range(3)])
    new_cell = atoms.cell.array.copy()
    for i in range(3):
        new_cell[i] *= scale[i]
    out = atoms.copy()
    out.set_cell(new_cell, scale_atoms=True)
    return out


def parse_sites(spec: str, *, default_symbol: str | None = None) -> list[tuple[str, float, float, float]]:
    """Parse fractional sites, requiring a symbol unless a default is supplied."""
    result = []
    for item in spec.split(";"):
        if not item.strip():
            continue
        prefix, separator, coords = item.rpartition(":")
        symbol = prefix.strip() if separator else default_symbol
        if not symbol:
            raise ValueError("Expected an element symbol before the coordinates")
        x, y, z = (float(value) for value in coords.split(","))
        if not np.isfinite((x, y, z)).all():
            raise ValueError("Fractional coordinates must be finite")
        result.append((symbol, x, y, z))
    return result
