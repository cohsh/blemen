"""Check the polyhedra inputs and geometry."""
from __future__ import annotations

import numpy as np

from blemen.polyhedra import (
    build_polyhedra,
    parse_polyhedra_spec,
)


def test_parse_polyhedra_spec():
    out = parse_polyhedra_spec("S-F:6;C-F:4")
    assert out == [("S", "F", 6), ("C", "F", 4)]


def test_build_polyhedra_finds_octahedron(octahedral_SF6):
    ph = build_polyhedra(octahedral_SF6, "S-F:6", rotation="0x,0y,0z")
    assert len(ph) == 1
    assert ph[0]["vertices"].shape == (6, 3)
    assert len(ph[0]["triangles"]) == 8


def test_build_polyhedra_color_uses_palette(octahedral_SF6):
    ph = build_polyhedra(octahedral_SF6, "S-F:6", rotation="0x,0y,0z",
                         palette="jmol")
    from ase.data.colors import jmol_colors
    np.testing.assert_allclose(ph[0]["color"], jmol_colors[16])


def test_build_polyhedra_color_override_wins(octahedral_SF6):
    ph = build_polyhedra(octahedral_SF6, "S-F:6", rotation="0x,0y,0z",
                         palette="jmol",
                         color_override={"S": (0.30, 0.30, 0.42)})
    np.testing.assert_array_almost_equal(ph[0]["color"], (0.30, 0.30, 0.42))


def test_build_polyhedra_empty_for_missing_center(octahedral_SF6):
    assert build_polyhedra(octahedral_SF6, "C-F:6",
                            rotation="0x,0y,0z") == []


def test_primitive_cell_counts_both_periodic_images(cubic_perovskite_KMgF3):
    ph, = build_polyhedra(cubic_perovskite_KMgF3, "Mg-F:6", rotation="0x")
    assert ph["vertices"].shape == (6, 3)
    distances = np.linalg.norm(ph["vertices"] - [2, 2, 2], axis=1)
    np.testing.assert_allclose(distances, 2.0)
    assert len(ph["triangles"]) == 8
