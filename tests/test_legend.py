"""Legend icons reuse the Blender scene and the selected material."""
import sys

import pytest
from ase import Atoms
from PIL import Image

from blemen import blender_backend
from blemen.legend import append_element_legend


@pytest.mark.parametrize("material, position", [("matte", "bottom"), ("glossy", "right")])
def test_one_blender_scene_per_legend(tmp_path, monkeypatch, material, position):
    output = tmp_path / "figure.png"
    Image.new("RGB", (120, 100), "white").save(output)
    calls = []

    def record(atoms, path, rotation, **options):
        calls.append((atoms.get_chemical_symbols(), options))
        Image.new("RGBA", (options["canvas_width"], 32), (12, 23, 34, 255)).save(path)

    monkeypatch.setattr(blender_backend, "render_blender", record)
    append_element_legend(
        output, Atoms("CrSbCr"), "jmol", position=position, icon_px=32,
        extra_symbols=["O"], material=material, engine="eevee", samples=12,
    )
    (symbols, options), = calls
    assert symbols == ["O", "Cr", "Sb"]
    assert options["material"] == material
    assert options["engine"] == "eevee" and options["samples"] == 12
    assert options["canvas_width"] == 96 and options["transparent_bg"]
    with Image.open(output) as result:
        assert (12, 23, 34) in result.getdata()
        assert result.width > 120 if position == "right" else result.height > 100


def test_missing_blender_preserves_legend_input(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "bpy", None)
    output = tmp_path / "figure.png"
    Image.new("RGB", (40, 40), "white").save(output)
    original = output.read_bytes()
    with pytest.raises(RuntimeError, match="Blender"):
        append_element_legend(output, Atoms("Cr"), "jmol")
    assert output.read_bytes() == original
