"""Hull edges of coordination polyhedra (Blender overlay) without face diagonals."""
import numpy as np
import pytest

from blemen import build_cage, cage_bonds
from blemen.blender_backend import hull_edges
from blemen.polyhedra import _convex_hull_triangles
from blemen.tetrahedron import build_tetrahedron


def test_octahedron_has_twelve_edges():
    pts = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)
    edges = hull_edges(pts, _convex_hull_triangles(pts))
    assert len(edges) == 12
    assert all(abs(np.linalg.norm(pts[a] - pts[b]) - np.sqrt(2)) < 1e-9 for a, b in edges)


def test_cube_drops_face_diagonals():
    pts = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float)
    edges = hull_edges(pts, _convex_hull_triangles(pts))
    assert len(edges) == 12
    assert all(abs(np.linalg.norm(pts[a] - pts[b]) - 1.0) < 1e-9 for a, b in edges)


@pytest.mark.parametrize("shape, count, edges, degree", [
    ("tetrahedron", 4, 6, 3),
    ("cube", 8, 12, 3),
    ("octahedron", 6, 12, 4),
    ("dodecahedron", 20, 30, 3),
    ("icosahedron", 12, 30, 5),
])
def test_regular_solid_edges(shape, count, edges, degree):
    atoms = build_cage(shape, edge_length=2.5)
    assert len(atoms) == count + 1
    assert not atoms.numbers.any()
    vertices = atoms.positions[:-1]
    np.testing.assert_allclose(vertices.mean(axis=0), atoms.positions[-1], atol=1e-12)
    radii = np.linalg.norm(vertices, axis=1)
    np.testing.assert_allclose(radii, radii[0])
    pairs = cage_bonds(atoms, [-1], n_vertices=count)
    assert len(set(pairs)) == len(pairs) == edges
    indices = np.asarray(pairs)
    np.testing.assert_array_equal(np.bincount(indices.ravel()), np.full(count, degree))
    vectors = vertices[indices[:, 0]] - vertices[indices[:, 1]]
    np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 2.5)


def test_tetrahedron_matches_regular_cage():
    tetrahedron = build_tetrahedron(6, 2.0, 14)
    assert tetrahedron == build_cage("tetrahedron", vertex_Z=6, edge_length=2.0, center_Z=14)
    assert tetrahedron.get_chemical_symbols() == ["C"] * 4 + ["Si"]
    with pytest.raises(ValueError, match="shape"):
        build_cage("unsupported")


def test_flat_shell_has_only_boundary_edges():
    from ase import Atoms

    atoms = Atoms("CNSiHX", positions=[(1, 0, 1), (0, 1, 0), (-1, 0, -1),
                                     (0, -1, 0), (0, 0, 0)])
    assert cage_bonds(atoms, [4]) == [(0, 1), (0, 3), (1, 2), (2, 3)]
