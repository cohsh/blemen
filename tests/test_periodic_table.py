"""Tile geometry, activation and Blender rendering of element symbols."""
import sys
import subprocess

import pytest
from PIL import Image

from blemen import PT_LAYOUT, build_cells, cli, render_table
from blemen.periodic_table import DARK_TILE, WARM, _height


def test_table_covers_all_elements():
    assert len(PT_LAYOUT) == len(set(PT_LAYOUT.values())) == 118
    assert [PT_LAYOUT[x] for x in ("H", "He", "Fe", "La", "Lu", "Ac", "Lr", "Rf", "Og")] == [
        (1, 1), (18, 1), (8, 4), (3, 9), (17, 9), (3, 10), (17, 10), (4, 7), (18, 7)]
    assert len(build_cells()) == 118


def test_height_colour_and_activation_are_independent():
    by_symbol = {c["elem"]: c for c in build_cells(
        values={"C": 0.25, "O": 0, "Li": -1, "Ag": 2},
        highlight=["N", "C"], color={"C": (0, 1, 0)})}
    assert _height(by_symbol["C"], 1, 3) == 2
    assert by_symbol["C"]["base"] == [0, 1, 0]
    assert by_symbol["N"]["base"] == list(WARM)
    assert _height(by_symbol["N"], 1, 3) == 3
    assert by_symbol["O"]["active"] and _height(by_symbol["O"], 1, 3) == 1
    assert not by_symbol["Ar"]["active"] and by_symbol["Ar"]["base"] == list(DARK_TILE)
    assert by_symbol["Ag"]["value"] == 1 and by_symbol["Li"]["value"] == 0


def test_auto_window_and_colour():
    cells = build_cells(highlight=["C", "N", "O"], color=(0.1, 0.2, 1), window="auto", pad=0)
    assert [c["elem"] for c in cells] == ["C", "N", "O"]
    assert all(c["base"] == [0.1, 0.2, 1] for c in cells)
    assert {c["elem"] for c in build_cells(highlight="Fe", window="auto")} == {
        "Mn", "Fe", "Co", "Tc", "Ru", "Rh"}
    assert len(build_cells(window="auto")) == 118


@pytest.mark.parametrize("kwargs", [
    {"highlight": ["Zz"]}, {"values": {"Fe": float("nan")}}, {"window": "some"},
    {"pad": -1}, {"color": (1, 1, 2), "highlight": ["Co"]}, {"size": (0, 300)},
    {"supersample": 0}, {"tilt_deg": 90}, {"az_deg": float("inf")}, {"th_max": 0},
])
def test_invalid_options_preserve_file(tmp_path, kwargs):
    out = tmp_path / "keep.png"
    out.write_bytes(b"keep")
    with pytest.raises(ValueError):
        render_table(out, **kwargs)
    assert out.read_bytes() == b"keep"


def test_cli(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(cli, "render_table", lambda out, **kw: calls.append((out, kw)))
    out = tmp_path / "tiles.png"
    monkeypatch.setattr(sys, "argv", [
        "blemen", "periodic-table", "--values", "C=0.25,N=0.64", "--highlight", "O,F",
        "--color-override", "N:0,0.6,1", "--window", "auto", "--az", "0", "--size", "800x450",
        "-o", str(out)])
    cli.main()
    (target, opts), = calls
    assert target == out and opts["values"] == {"C": 0.25, "N": 0.64}
    assert opts["highlight"] == ["O", "F"] and opts["window"] == "auto"
    assert opts["az_deg"] == 0 and opts["size"] == (800, 450)
    assert opts["color"] == {"N": (0, 0.6, 1)} and opts["engine"] == "eevee"


def test_table_render_requires_blender(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "bpy", None)
    with pytest.raises(RuntimeError, match="Blender"):
        render_table(tmp_path / "table.png", highlight=["Fe"])


def test_table_render(tmp_path):
    out = tmp_path / "table.png"
    subprocess.run([sys.executable, "-m", "blemen.cli", "periodic-table", "--engine", "cycles",
                    "--samples", "2", "--values", "Al=0.8,P=0.2", "--window", "auto",
                    "--size", "192x240", "--az", "-12", "--supersample", "2", "-o", str(out)],
                   check=True)
    with Image.open(out) as image:
        assert image.mode == "RGBA" and image.size == (192, 240)
        assert not image.info
        assert image.getchannel("A").getextrema() == (0, 255)
        left, top, right, bottom = image.getbbox()
        assert 0 < left < right < image.width and 0 < top < bottom < image.height
