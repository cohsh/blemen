"""Synthetic crystal structures for Blemen tests."""
from __future__ import annotations

import pytest
from ase import Atoms


@pytest.fixture
def rocksalt_NaCl() -> Atoms:
    """Conventional cubic NaCl cell: 4 Na + 4 Cl, a = 5.64 Å."""
    a = 5.64
    return Atoms(
        symbols=["Na"] * 4 + ["Cl"] * 4,
        scaled_positions=[
            (0.0, 0.0, 0.0), (0.5, 0.5, 0.0),
            (0.5, 0.0, 0.5), (0.0, 0.5, 0.5),
            (0.5, 0.5, 0.5), (0.0, 0.0, 0.5),
            (0.0, 0.5, 0.0), (0.5, 0.0, 0.0),
        ],
        cell=[a, a, a],
        pbc=True,
    )


@pytest.fixture
def cubic_perovskite_KMgF3() -> Atoms:
    """Simple cubic Pm-3m KMgF3: 1 K + 1 Mg + 3 F, a = 4.0 Å."""
    a = 4.0
    return Atoms(
        symbols=["K", "Mg", "F", "F", "F"],
        scaled_positions=[
            (0.0, 0.0, 0.0),
            (0.5, 0.5, 0.5),
            (0.5, 0.5, 0.0),
            (0.5, 0.0, 0.5),
            (0.0, 0.5, 0.5),
        ],
        cell=[a, a, a],
        pbc=True,
    )


@pytest.fixture
def octahedral_SF6() -> Atoms:
    """S at the centre of a regular octahedron of six F atoms — used to exercise
    polyhedron geometry without periodic-image complications."""
    a = 1.6
    return Atoms(
        symbols=["S"] + ["F"] * 6,
        positions=[
            (0.0, 0.0, 0.0),
            ( a, 0, 0), (-a, 0, 0),
            (0,  a, 0), (0, -a, 0),
            (0, 0,  a), (0, 0, -a),
        ],
        cell=[10, 10, 10],
        pbc=False,
    )
