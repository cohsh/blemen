"""Every render needs Blender."""
import sys

import pytest

from blemen import cli
from blemen.blender_backend import _resolve_engine, render_blender


@pytest.mark.parametrize("version, expected", [((4, 2, 0), "BLENDER_EEVEE_NEXT"), ((5, 0, 1), "BLENDER_EEVEE")])
def test_engines(version, expected):
    assert _resolve_engine("cycles", version) == "CYCLES"
    assert _resolve_engine("eevee", version) == expected
    with pytest.raises(ValueError):
        _resolve_engine("other", version)


def test_render_requires_blender(monkeypatch, rocksalt_NaCl, tmp_path):
    monkeypatch.setitem(sys.modules, "bpy", None)
    target = tmp_path / "missing.png"
    with pytest.raises(RuntimeError, match="requires the Blender Python module"):
        render_blender(rocksalt_NaCl, target, "0x")
    assert not target.exists()


def test_render_rejects_unknown_option(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["blemen", "render", "cell.cif", "--unknown-option"])
    with pytest.raises(SystemExit) as error:
        cli.main()
    assert error.value.code == 2
    assert "--unknown-option" in capsys.readouterr().err


def test_cage_routes_to_blender(monkeypatch, tmp_path):
    from blemen import tetrahedron
    received = {}
    monkeypatch.setattr(tetrahedron, "render_blender", lambda *a, **kw: received.update(kw))
    tetrahedron.render_cage(tmp_path / "cage.png")
    assert received["frame_edges"] == []
    assert received["n_ghost"] == 1
    assert len(received["bonds"]) == 6


def test_cage_uses_explicit_dimensions_and_distinct_vertices(monkeypatch, tmp_path):
    from blemen import tetrahedron

    calls = []
    monkeypatch.setattr(tetrahedron, "render_blender",
                        lambda atoms, *a, **kw: calls.append((atoms, kw)))
    monkeypatch.setattr(sys, "argv", [
        "blemen", "cage", "--element", "C", "--center", "C",
        "--edge", "2", "-o", str(tmp_path / "cage.png")])
    cli.main()
    (atoms, options), = calls
    assert options["n_ghost"] == 0
    assert len(options["bonds"]) == 6
    for i, j in options["bonds"]:
        assert 0 <= i < j < 4
        assert atoms.get_distance(i, j) == pytest.approx(2)


@pytest.mark.parametrize("edge", [0, -1, float("nan"), float("inf")])
def test_cage_invalid_size(edge):
    from blemen.tetrahedron import build_tetrahedron

    with pytest.raises(ValueError, match="edge length"):
        build_tetrahedron(edge_length=edge)
