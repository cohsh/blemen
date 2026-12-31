"""Crystal-system view presets and auto-rotation routing."""
from __future__ import annotations


import numpy as np
from ase import Atoms

from blemen.scene import rotation_matrix
from blemen.views import VIEW_PRESETS, auto_rotation, crystal_system_from_spglib


def test_view_presets_have_required_keys():
    expected = {"110-tilt", "111-tilt", "001", "100"}
    assert expected.issubset(VIEW_PRESETS.keys())


def test_view_preset_strings_are_ase_rotation_format():
    for key, rot in VIEW_PRESETS.items():
        for part in rot.split(","):
            part = part.strip()
            assert part[-1] in "xyz", f"{key}: invalid axis in {part!r}"
            float(part[:-1])


def test_crystal_system_for_rocksalt(rocksalt_NaCl):
    cs = crystal_system_from_spglib(rocksalt_NaCl)
    assert cs == "cubic"


def test_crystal_system_for_perovskite(cubic_perovskite_KMgF3):
    assert crystal_system_from_spglib(cubic_perovskite_KMgF3) == "cubic"


def test_auto_rotation_returns_string_and_label(rocksalt_NaCl):
    rot, label = auto_rotation(rocksalt_NaCl)
    assert isinstance(rot, str) and rot
    assert isinstance(label, str) and label
    assert "tilt" in label


def test_auto_view_projects_c_axis_up(rocksalt_NaCl):
    skew = Atoms("Si", cell=[[3, 0, 0], [1, 4, 0], [-.4, .8, 5]], pbc=True)
    for atoms in (rocksalt_NaCl, skew):
        rotation, _ = auto_rotation(atoms)
        x, y, _ = atoms.cell[2] @ rotation_matrix(rotation)
        assert abs(x) < 1e-9 and y > 0
    for name in ("111-tilt", "110-tilt", "ortho", "tilt", "tet-tilt", "perspective"):
        assert np.isclose(rotation_matrix(VIEW_PRESETS[name])[2, 0], 0)
