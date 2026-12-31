"""Select camera rotations from crystal symmetry and projected positions."""
from __future__ import annotations

from .scene import rotation_matrix

import numpy as np
import spglib
from ase import Atoms

from .cell import _cell_tuple


VIEW_PRESETS: dict[str, str] = {
    "111":         "-45z,-54.7356y",
    "111-tilt":    "-34z,-63x",
    "110-tilt":    "-29z,-74x",
    "001":         "0x,0y,0z",
    "100":         "-90x,0y,-90z",
    "tilt":        "26z,-72x",
    "tet-tilt":    "18z,-75x",
    "ortho":       "22z,-70x",
    "perspective": "30z,-65x",
}


def crystal_system_from_spglib(atoms: Atoms, symprec: float = 1e-3) -> str:
    """Return the crystal system inferred from the space group, defaulting to triclinic."""
    sg = spglib.get_spacegroup(_cell_tuple(atoms), symprec=symprec)
    if sg is None:
        return "triclinic"
    n = int(sg.split("(")[-1].rstrip(") "))
    if 195 <= n <= 230:
        return "cubic"
    if 168 <= n <= 194:
        return "hexagonal"
    if 143 <= n <= 167:
        return "trigonal"
    if 75 <= n <= 142:
        return "tetragonal"
    if 16 <= n <= 74:
        return "orthorhombic"
    if 3 <= n <= 15:
        return "monoclinic"
    return "triclinic"


def parse_rotation_to_matrix(rot_str: str) -> np.ndarray:
    """Use the same rotation as the Blender scene when scoring a view."""
    return rotation_matrix(rot_str)


def projection_score(atoms: Atoms, rot_str: str) -> float:
    """Return the minimum distance between projected atom centres.

    A larger distance indicates better separation in the image plane.
    The score is zero for fewer than two atoms."""
    R = parse_rotation_to_matrix(rot_str)
    proj = atoms.positions @ R
    xy = proj[:, :2]
    n = len(xy)
    if n < 2:
        return 0.0
    diffs = xy[:, None, :] - xy[None, :, :]
    d2 = (diffs ** 2).sum(-1)
    np.fill_diagonal(d2, np.inf)
    return float(np.sqrt(d2.min()))


def auto_rotation(atoms: Atoms, symprec: float = 1e-3) -> tuple[str, str]:
    """Choose a view with the projected c axis upright, including for skew cells."""
    sys_ = crystal_system_from_spglib(atoms, symprec=symprec)
    if sys_ == "cubic":
        candidates = ["111-tilt", "110-tilt"]
        preset = max(candidates, key=lambda k: projection_score(atoms, VIEW_PRESETS[k]))
        sys_ = f"cubic/{preset}"
    else:
        preset = {"hexagonal": "tilt", "trigonal": "tilt", "tetragonal": "tet-tilt",
                  "orthorhombic": "ortho"}.get(sys_, "perspective")
    rotation = VIEW_PRESETS[preset]
    x, y, _ = atoms.cell[2] @ rotation_matrix(rotation)
    if abs(x) > 1e-10 or y < 0:
        rotation += f",{np.degrees(np.arctan2(x, y)):.12f}z"
    return rotation, sys_


def _resolve_view(atoms, rotation, view, symprec):
    """Resolve the camera before inserting any display copies."""
    if rotation is not None:
        return rotation, "manual"
    if view == "auto":
        return auto_rotation(atoms, symprec=symprec)
    if view not in VIEW_PRESETS:
        raise ValueError(f"Unknown view {view}")
    return VIEW_PRESETS[view], view
