"""Exercise the real Blender runtime in a separate process."""
import subprocess
import sys

from ase.io import write
from PIL import Image


def test_blender_still(tmp_path, cubic_perovskite_KMgF3):
    source, target = tmp_path / "fluoride.cif", tmp_path / "fluoride.png"
    write(source, cubic_perovskite_KMgF3)
    subprocess.run(
        [sys.executable, "-m", "blemen.cli", "render", str(source), "-o", str(target),
         "--engine", "cycles", "--samples", "2", "--canvas-width", "192",
         "--polyhedra", "Mg-F:6", "--bonds", "Mg-F:2.1",
         "--legend", "right", "--material", "glossy"],
        check=True,
    )
    with Image.open(target) as im:
        assert im.format == "PNG" and im.width > 192 and im.height > 0
        assert not set(im.info).intersection({"File", "Date", "Time", "exif", "Scene"})
        assert max(im.convert("L").getextrema()) - min(im.convert("L").getextrema()) > 64
