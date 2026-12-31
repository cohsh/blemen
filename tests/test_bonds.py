"""Specific bond detection."""
from __future__ import annotations

from blemen.bonds import detect_bonds, parse_bond_spec


def test_parse_bond_spec_basic():
    assert parse_bond_spec("S-F") == [("S", "F", None)]


def test_parse_bond_spec_with_cutoff_override():
    out = parse_bond_spec("S-F:1.9;C-F")
    assert out == [("S", "F", 1.9), ("C", "F", None)]


def test_parse_bond_spec_ignores_blank_entries():
    assert parse_bond_spec("S-F;; ;C-F") == [("S", "F", None), ("C", "F", None)]


def test_detect_bonds_finds_octahedral_six(octahedral_SF6):
    bonds = detect_bonds(octahedral_SF6, "S-F")
    assert len(bonds) == 6
    assert {0} == {a for a, b in bonds}
    assert {1, 2, 3, 4, 5, 6} == {b for a, b in bonds}


def test_detect_bonds_respects_explicit_cutoff(octahedral_SF6):
    assert detect_bonds(octahedral_SF6, "S-F:1.5") == []


def test_detect_bonds_skips_missing_elements(octahedral_SF6):
    assert detect_bonds(octahedral_SF6, "C-F") == []


def test_detect_bonds_skips_appended_marker(rocksalt_NaCl):
    from blemen import append_ghost_atoms, parse_ghost_spec

    atoms = rocksalt_NaCl.copy()
    spec = "Na-Cl:3"
    original = detect_bonds(atoms, spec)
    added = append_ghost_atoms(atoms, parse_ghost_spec("Na:0.25,0.25,0.25"))
    assert original and len(detect_bonds(atoms, spec)) > len(original)
    assert detect_bonds(atoms, spec, exclude_last=added) == original


def test_incomplete_cage_ignores_markers_and_other_species(rocksalt_NaCl):
    from blemen import cage_bonds

    atoms = rocksalt_NaCl
    assert len(cage_bonds(atoms, [0], "Cl")) == 6
    assert cage_bonds(atoms, [0], "Cl", exclude_last=1) == []
    assert cage_bonds(atoms, [0], "Na") == []
