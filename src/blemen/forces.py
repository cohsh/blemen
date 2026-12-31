"""Read and validate per-atom vectors for Blender arrows."""
from __future__ import annotations

import numpy as np
from ase import Atoms
from .palette import parse_rgb as parse_force_color  # noqa: F401


DEFAULT_FORCE_COLOR = (0.96, 0.96, 0.99)


def resolve_forces(atoms: Atoms, forces) -> np.ndarray | None:
    """Return one three-component vector per atom, or ``None`` to omit arrows.

    Pass an array, a string path to a NumPy file, or ``'auto'`` to request
    forces from the attached ASE calculator. Each row corresponds to the atom
    at the same index. If the array has fewer rows than atoms, the remaining
    vectors are zero. Extra rows raise ``ValueError``."""
    if forces is None:
        return None
    if isinstance(forces, str):
        if forces == "auto":
            arr = atoms.get_forces()
        else:
            arr = np.load(forces)
    else:
        arr = np.asarray(forces, dtype=float)
    arr = np.asarray(arr, dtype=float)
    if arr.ndim != 2 or arr.shape[1] != 3:
        raise ValueError(
            f"forces must be (N, 3); got array of shape {arr.shape}"
        )
    n = len(atoms)
    if arr.shape[0] == n:
        return arr
    if arr.shape[0] < n:
        padded = np.zeros((n, 3), dtype=float)
        padded[: arr.shape[0]] = arr
        return padded
    raise ValueError(
        f"forces has {arr.shape[0]} rows but the structure has {n} atoms"
    )
