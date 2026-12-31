"""Test projection and placement of element labels."""
import numpy as np

from blemen.site_labels import _representatives, _screen_px, append_site_labels


def _info():
    # The two iron atoms have different depths.
    return {
        "frame": (0.0, 0.0, 10.0, 10.0),
        "canvas": (100, 100),
        "pos_rot": np.array([[2.0, 8.0, 1.0],
                             [8.0, 2.0, 0.0],
                             [2.5, 8.0, 0.5]]),
        "numbers": np.array([26, 28, 26]),
    }


def test_screen_px_is_linear_with_yflip():
    px, py, pz = _screen_px(_info())
    assert abs(px[0] - 20.0) < 1e-9
    assert abs(py[0] - 20.0) < 1e-9
    assert abs(px[1] - 80.0) < 1e-9 and abs(py[1] - 80.0) < 1e-9
    assert pz[0] == 1.0


def test_representatives_pick_front_and_outermost():
    reps = _representatives(_info())
    assert set(reps) == {26, 28}
    # The nearer iron atom lies above the median depth.
    assert reps[26] == (20.0, 20.0)
    assert reps[28] == (80.0, 80.0)


def test_markers_are_not_labelled_as_elements():
    info = _info()
    info["numbers"] = np.array([6, 0, 14])
    info["n_ghost"] = 1
    assert set(_representatives(info)) == {6}


def test_append_site_labels_widens_and_writes(tmp_path):
    from PIL import Image
    p = tmp_path / "crystal.png"
    Image.new("RGB", (100, 100), (255, 255, 255)).save(p)
    append_site_labels(p, _info(), palette="jmol")
    out = Image.open(p)
    assert out.width > 100 and out.height == 100
