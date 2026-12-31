"""Cell-level transforms: spglib reductions + boundary image replication."""
from __future__ import annotations

import numpy as np

from blemen.cell import (
    add_boundary_images,
    reduce_to_primitive,
    standardize_conventional,
)


def test_standardize_returns_conventional_for_rocksalt(rocksalt_NaCl):
    out = standardize_conventional(rocksalt_NaCl)
    assert len(out) == 8
    cellpar = out.cell.cellpar()
    np.testing.assert_array_almost_equal(cellpar[3:], [90, 90, 90])
    assert abs(cellpar[0] - cellpar[1]) < 1e-3
    assert abs(cellpar[0] - cellpar[2]) < 1e-3


def test_primitive_is_smaller_than_conventional(rocksalt_NaCl):
    prim = reduce_to_primitive(rocksalt_NaCl)
    conv = standardize_conventional(rocksalt_NaCl)
    assert len(prim) <= len(conv)
    assert len(prim) == 2


def test_add_boundary_images_duplicates_corner_atoms(rocksalt_NaCl):
    # An atom at (0,0,0) should be replicated to all 8 cell corners.
    augmented = add_boundary_images(rocksalt_NaCl)
    n_after = len(augmented)
    assert n_after > len(rocksalt_NaCl)


def test_add_boundary_images_idempotent_for_atoms_inside_cell():
    """If no atom sits on a cell face / edge / corner the augmented count
    equals the original count."""
    from ase import Atoms
    atoms = Atoms("Si", positions=[(2.0, 2.0, 2.0)], cell=[4, 4, 4], pbc=True)
    augmented = add_boundary_images(atoms)
    assert len(augmented) == 1


def test_match_cell_preserves_shape_and_fractional_positions(tmp_path, rocksalt_NaCl):
    from ase import Atoms
    from ase.io import write
    from blemen import match_cell_to

    reference = tmp_path / "reference.cif"
    write(reference, rocksalt_NaCl)
    original = Atoms("SiC", scaled_positions=[[0, 0, 0], [0.25, 0.4, 0.5]],
                     cell=[3, 4, 5, 75, 80, 90], pbc=True)
    before = original.copy()
    matched = match_cell_to(original, reference)
    assert original == before
    np.testing.assert_allclose(matched.cell.lengths(), rocksalt_NaCl.cell.lengths())
    np.testing.assert_allclose(matched.cell.angles(), original.cell.angles())
    np.testing.assert_allclose(matched.get_scaled_positions(), original.get_scaled_positions())
