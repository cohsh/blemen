"""Shared camera, element styling and command dispatch."""
import sys

import numpy as np
import pytest

from blemen import cli
from blemen.ghost import GHOST_COLOR, GHOST_RADIUS_SCALE
from blemen.palette import DEFAULT_PALETTE, PALETTES, palette_colors, slide_radii
from blemen.scene import atom_style, camera_frame, cell_corners, cell_edges


def test_styles_and_ghost_priority(rocksalt_NaCl):
    atoms = rocksalt_NaCl
    base = slide_radii(atoms.numbers)
    colors, radii = atom_style(atoms, DEFAULT_PALETTE, {"Cl": (1, 0, 0)}, {"Cl": 2}, 1)
    np.testing.assert_equal(colors[-2], [1, 0, 0])
    np.testing.assert_equal(colors[-1], GHOST_COLOR)
    assert radii[-2] == pytest.approx(base[-2] * 2)
    assert radii[-1] == pytest.approx(base[-1] * 2 * GHOST_RADIUS_SCALE)
    assert DEFAULT_PALETTE in PALETTES
    for name in PALETTES:
        rgb = palette_colors(np.arange(1, 119), name)
        assert rgb.shape == (118, 3) and np.all((0 <= rgb) & (rgb <= 1))


def test_skew_cell_and_fixed_camera():
    lattice = np.array([[2, 0, 0], [1, 3, 0], [0, 0, 4]])
    corners = cell_corners(lattice)
    edges = cell_edges(lattice)
    assert len({tuple(a) + tuple(b) for a, b in edges}) == 12
    for start, end in edges:
        assert any(np.array_equal(end - start, v) for v in lattice)
    fixed = (-1, -2, 5, 6)
    assert camera_frame(corners, np.ones(3), 300, fixed) == (fixed, 2, 2, 8, 4, 400)


def test_render_passes_bonds_to_blender(monkeypatch, tmp_path, rocksalt_NaCl):
    import blemen.blender_backend as backend

    captured = {}
    monkeypatch.setattr(backend, "render_blender", lambda *args, **kw: captured.update(kw))
    monkeypatch.setattr(cli, "read_structure", lambda *a, **k: rocksalt_NaCl)
    monkeypatch.setattr(sys, "argv", ["blemen", "render", "cell.cif",
                                       "--bonds", "Na-Cl:3", "--no-boundary", "-o", str(tmp_path / "fig.png")])
    cli.main()
    assert captured["bonds"]


def test_mixed_sites_and_legend_share_only_real_atoms(monkeypatch, tmp_path, rocksalt_NaCl):
    from blemen import blender_backend

    drawn, legend = {}, {}
    monkeypatch.setattr(cli, "read_structure", lambda *a, **kw: rocksalt_NaCl)
    monkeypatch.setattr(blender_backend, "render_blender", lambda *a, **kw: drawn.update(kw))
    monkeypatch.setattr(cli, "append_element_legend", lambda *a, **kw: legend.update(kw))
    monkeypatch.setattr(sys, "argv", [
        "blemen", "render", "cell.cif", "--no-boundary", "--legend", "right",
        "--ghost", "0.25,0.25,0.25", "--cage", "--occupancy", "Na=Na:0.75,K:0.25",
        "--color-override", "Na:0,1,0", "--radius-override", "Na:0.8",
        "-o", str(tmp_path / "salt.png")])
    cli.main()
    assert drawn["n_ghost"] == 1
    assert len(drawn["bonds"]) == 6
    assert all(i < j < 8 for i, j in drawn["bonds"])
    assert set(drawn["occupancies"]) == {0, 1, 2, 3}
    assert legend["extra_symbols"] == ["K", "Na"]
    assert drawn["radius_override"] == {"Na": 0.8}
    assert drawn["color_override"] == legend["color_override"] == {"Na": (0, 1, 0)}


def test_coordinate_only_markers_and_explicit_symbols():
    from blemen import parse_ghost_spec, parse_highlight_spec

    assert parse_ghost_spec("0.2,0.3,0.4; Si:0,0,0") == [
        (0, 0.2, 0.3, 0.4), (14, 0, 0, 0)]
    with pytest.raises(ValueError, match="symbol"):
        parse_highlight_spec("0,0,0")
    with pytest.raises(ValueError, match="symbol"):
        parse_ghost_spec("Xx:0,0,0")
    with pytest.raises(ValueError, match="finite"):
        parse_ghost_spec("nan,0,0")


def test_marker_positions_in_a_skew_cell():
    from ase import Atoms
    from blemen import append_ghost_atoms, parse_ghost_spec

    cell = [[2, 0, 0], [1, 4, 0], [0, 0, 6]]
    sites = Atoms("Si", positions=[[0, 0, 0]], cell=cell, pbc=True)
    markers = parse_ghost_spec("0.5,0.25,0.5")
    assert append_ghost_atoms(sites, markers) == 1
    assert list(sites.numbers) == [14, 0]
    np.testing.assert_allclose(sites.positions, [[0, 0, 0], [1.25, 1, 3]])
    np.testing.assert_allclose(sites.cell.array, cell)
