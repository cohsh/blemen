"""Construct coordination shells for Blender from periodic atomic positions."""
from __future__ import annotations

import numpy as np
from ase import Atoms

from .palette import DEFAULT_PALETTE, symbol_color


def parse_polyhedra_spec(spec: str) -> list[tuple[str, str, int]]:
    """Parse the central element, vertex element and coordination number.

    For example, ``S-F:6;C-F:4`` selects six fluorine neighbours for each
    sulphur atom and four for each carbon atom."""
    out: list[tuple[str, str, int]] = []
    for item in spec.split(";"):
        item = item.strip()
        if not item:
            continue
        pair, n_s = item.split(":", 1)
        a, b = pair.split("-")
        out.append((a.strip(), b.strip(), int(n_s)))
    return out


def _first_shell_mic(atoms: Atoms, center_idx: int,
                     vertex_indices: np.ndarray, n: int,
                     dedup_tol: float = 1e-3) -> np.ndarray:
    """Return distinct neighbours, including equivalent sites in adjacent cells."""
    if n <= 0:
        raise ValueError("Coordination number must be positive")
    center = atoms.positions[center_idx]
    delta = atoms.get_distances(center_idx, vertex_indices, mic=True, vector=True)
    # Include both faces when a neighbour is on a half-cell boundary.
    from itertools import product
    axes = [(-1, 0, 1) if periodic else (0,) for periodic in atoms.pbc]
    offsets = np.asarray(list(product(*axes))) @ atoms.cell.array
    vectors = (delta[:, None, :] + offsets).reshape(-1, 3)
    distances = np.linalg.norm(vectors, axis=1)
    distinct = []
    for index in np.argsort(distances, kind="stable"):
        if distances[index] < dedup_tol:
            continue
        point = center + vectors[index]
        if any(np.linalg.norm(point - previous) < dedup_tol for previous in distinct):
            continue
        distinct.append(point)
        if len(distinct) == n:
            break
    return np.asarray(distinct)


def _convex_hull_triangles(points: np.ndarray) -> list[tuple[int, int, int]]:
    """Return vertex indices for the triangles on the convex hull."""
    from scipy.spatial import ConvexHull
    hull = ConvexHull(points)
    tris: list[tuple[int, int, int]] = []
    for simplex in hull.simplices:
        if len(simplex) == 3:
            tris.append((int(simplex[0]), int(simplex[1]), int(simplex[2])))
        else:
            for k in range(1, len(simplex) - 1):
                tris.append((int(simplex[0]), int(simplex[k]),
                             int(simplex[k + 1])))
    return tris


def hull_edges(points: np.ndarray, tris) -> list[tuple[int, int]]:
    """Return hull edges, omitting diagonals shared by coplanar triangles."""
    points = np.asarray(points, dtype=float)
    normals = []
    for a, b, c in tris:
        nv = np.cross(points[b] - points[a], points[c] - points[a])
        normals.append(nv / (np.linalg.norm(nv) or 1.0))
    owners: dict[tuple[int, int], list[int]] = {}
    for t, (a, b, c) in enumerate(tris):
        for e in ((a, b), (b, c), (c, a)):
            owners.setdefault(tuple(sorted((int(e[0]), int(e[1])))), []).append(t)
    edges = []
    for e, ts in owners.items():
        if len(ts) == 2 and abs(float(np.dot(normals[ts[0]], normals[ts[1]]))) > 1.0 - 1e-6:
            continue
        edges.append(e)
    return sorted(edges)


def outline_edges(points: np.ndarray) -> list[tuple[int, int]]:
    """Return only the outer edges, including for a flat coordination shell."""
    from scipy.spatial import ConvexHull

    if len(points) < 2:
        return []
    centred = points - points.mean(axis=0)
    rank = np.linalg.matrix_rank(centred)
    if rank == 3:
        return hull_edges(points, _convex_hull_triangles(points))
    if rank == 2:
        # A coplanar shell is a polygon. Project onto its two principal axes.
        _, _, axes = np.linalg.svd(centred, full_matrices=False)
        pairs = ConvexHull(centred @ axes[:2].T).simplices
        return sorted(tuple(sorted(map(int, pair))) for pair in pairs)
    if rank == 1 and len(points) == 2:
        return [(0, 1)]
    return []


def coordination_hulls(atoms, spec, exclude_last=0):
    """Yield each distinct coordination shell in Cartesian coordinates."""
    real = atoms[:-exclude_last] if exclude_last else atoms
    symbols = real.get_chemical_symbols()
    for center, vertex, count in parse_polyhedra_spec(spec):
        ids = np.array([i for i, symbol in enumerate(symbols) if symbol == vertex], dtype=int)
        if not len(ids):
            continue
        seen = set()
        for index, symbol in enumerate(symbols):
            if symbol != center:
                continue
            points = _first_shell_mic(real, index, ids, count)
            if len(points) < 4 or np.linalg.matrix_rank(points - points[0]) < 3:
                continue
            key = tuple(sorted(map(tuple, np.round(points, 3))))
            if key not in seen:
                seen.add(key)
                yield index, center, points


def build_polyhedra(atoms: Atoms, spec: str, rotation: str,
                    palette: str = DEFAULT_PALETTE,
                    color_override: dict[str, tuple[float, float, float]] | None = None,
                    exclude_last: int = 0,
                    ) -> list[dict]:
    """Return faces and colours in rotated Cartesian coordinates."""
    from .scene import rotation_matrix
    matrix = rotation_matrix(rotation)
    return [dict(vertices=points @ matrix, triangles=_convex_hull_triangles(points),
                 color=symbol_color(symbol, palette, color_override))
            for _, symbol, points in coordination_hulls(atoms, spec, exclude_last)]
